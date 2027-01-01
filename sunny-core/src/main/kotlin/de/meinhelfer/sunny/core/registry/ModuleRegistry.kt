package de.meinhelfer.sunny.core.registry

import de.meinhelfer.sunny.core.registry.RegistryFailure.*
import de.meinhelfer.sunny.core.registry.RegistryResult.Accepted
import de.meinhelfer.sunny.core.registry.RegistryResult.Rejected

/**
 * One synthetic host per instance. The object supplied as hostAuthority is an in-process
 * identity token held by the trusted fixture owner. It does not authenticate a real caller.
 */
class ModuleRegistry(
    initialHost: RegistryHost,
    private val hostAuthority: Any,
    trustedFixtures: List<TrustedModuleFixture>,
) {
    private data class Entry(val fixture: TrustedModuleFixture, val status: ModuleStatus)
    private data class ActiveCapability(val module: ModuleKey, val capability: Capability, val adapterId: String)

    private data class State(
        val snapshot: RegistrySnapshot,
        val entries: Map<ModuleKey, Entry> = emptyMap(),
        val revokedTrust: Set<ModuleKey> = emptySet(),
        val availableRights: Map<ModuleKey, Set<String>> = emptyMap(),
        val activeRights: Map<ModuleKey, Set<String>> = emptyMap(),
        val previousVersions: Map<String, ModuleKey> = emptyMap(),
        val capabilities: Map<String, ActiveCapability> = emptyMap(),
    )

    private class Plan(
        val owner: ModuleRegistry,
        override val revision: Long,
        override val target: ModuleKey,
    ) : ActivationPlan

    private val lock = Any()
    private val catalog = checkedCatalog(initialHost, trustedFixtures)
    private var current = State(RegistrySnapshot(0, initialHost, emptyMap(), emptyMap()))

    fun snapshot(): RegistrySnapshot = synchronized(lock) { current.snapshot }

    fun register(authority: Any, manifest: ModuleManifest, digest: String): RegistryResult<RegistrySnapshot> =
        synchronized(lock) {
            if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
            val checked = checkedManifest(manifest) ?: return Rejected(INVALID_MANIFEST)
            if (!validDigest(digest)) return Rejected(INVALID_MANIFEST)
            val key = checked.key
            val registered = current.entries[key]
            if (registered != null && registered.fixture.digest != digest) return Rejected(VERSION_CONFLICT)
            val fixture = catalog[key] ?: return Rejected(UNTRUSTED)
            if (key in current.revokedTrust || fixture.digest != digest || fixture.manifest != checked) {
                return Rejected(UNTRUSTED)
            }
            if (registered != null) return Accepted(current.snapshot)
            publish(current.copy(entries = current.entries + (key to Entry(fixture, ModuleStatus.INACTIVE))))
        }

    fun planActivation(authority: Any, target: ModuleKey): RegistryResult<ActivationPlan> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (!validId(target.id)) return Rejected(UNKNOWN_MODULE)
        planFor(target)
    }

    fun planRollback(authority: Any, moduleId: String): RegistryResult<ActivationPlan> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (!validId(moduleId) || moduleId !in current.snapshot.activeVersions) return Rejected(NOT_ACTIVE)
        val target = current.previousVersions[moduleId] ?: return Rejected(NO_ROLLBACK)
        planFor(target)
    }

    fun activate(
        authority: Any,
        plan: ActivationPlan,
        approvedRights: Set<String>,
    ): RegistryResult<RegistrySnapshot> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (plan !is Plan || plan.owner !== this) return Rejected(INVALID_PLAN)
        if (plan.revision != current.snapshot.revision) return Rejected(STALE_REVISION)
        activationFailure(plan.target)?.let { return it }
        val entry = current.entries.getValue(plan.target)
        val rights = checkedRights(entry.fixture.manifest, approvedRights) ?: return Rejected(INVALID_RIGHTS)
        if (!current.availableRights[plan.target].orEmpty().containsAll(rights)) return Rejected(INVALID_RIGHTS)
        if (!rights.containsAll(requiredRights(entry.fixture.manifest))) return Rejected(MISSING_RIGHTS)

        val previous = current.snapshot.activeVersions[plan.target.id]
        val entries = current.entries.toMutableMap()
        val activeRights = current.activeRights.toMutableMap()
        val history = current.previousVersions.toMutableMap()
        if (previous != null) {
            entries[previous] = entries.getValue(previous).copy(status = ModuleStatus.INACTIVE)
            activeRights.remove(previous)
            history[plan.target.id] = previous
        }
        entries[plan.target] = entry.copy(status = ModuleStatus.ACTIVE)
        activeRights[plan.target] = rights
        publish(current.copy(entries = entries, activeRights = activeRights, previousVersions = history))
    }

    fun deactivate(authority: Any, moduleId: String, expectedRevision: Long): RegistryResult<RegistrySnapshot> =
        synchronized(lock) {
            if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
            if (expectedRevision != current.snapshot.revision) return Rejected(STALE_REVISION)
            if (!validId(moduleId)) return Rejected(NOT_ACTIVE)
            val key = current.snapshot.activeVersions[moduleId] ?: return Rejected(NOT_ACTIVE)
            if (current.snapshot.activeVersions.values.any { active ->
                    current.entries.getValue(active).fixture.manifest.dependencies.any { it.moduleId == moduleId }
                }
            ) return Rejected(ACTIVE_DEPENDENTS)
            val entry = current.entries.getValue(key)
            publish(
                current.copy(
                    entries = current.entries + (key to entry.copy(status = ModuleStatus.INACTIVE)),
                    activeRights = current.activeRights - key,
                    previousVersions = current.previousVersions - moduleId,
                ),
            )
        }

    /** Changes eligibility only. A restored right is never added to an existing activation. */
    fun setAvailableRights(
        authority: Any,
        key: ModuleKey,
        rights: Set<String>,
        expectedRevision: Long,
    ): RegistryResult<RegistrySnapshot> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (expectedRevision != current.snapshot.revision) return Rejected(STALE_REVISION)
        if (!validId(key.id)) return Rejected(UNKNOWN_MODULE)
        val entry = current.entries[key] ?: return Rejected(UNKNOWN_MODULE)
        if (key in current.revokedTrust) return Rejected(UNTRUSTED)
        val captured = checkedRights(entry.fixture.manifest, rights) ?: return Rejected(INVALID_RIGHTS)
        if (current.availableRights[key].orEmpty() == captured) return Accepted(current.snapshot)
        val available = if (captured.isEmpty()) {
            current.availableRights - key
        } else {
            current.availableRights + (key to captured)
        }
        val active = current.activeRights[key]?.let {
            current.activeRights + (key to it.intersect(captured))
        } ?: current.activeRights
        publish(reconcile(current.copy(availableRights = available, activeRights = active)))
    }

    /** Restoring a fixture reinstates eligibility for explicit replanning, never an activation. */
    fun setTrust(
        authority: Any,
        key: ModuleKey,
        trusted: Boolean,
        expectedRevision: Long,
    ): RegistryResult<RegistrySnapshot> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (expectedRevision != current.snapshot.revision) return Rejected(STALE_REVISION)
        if (!validId(key.id) || key !in catalog) return Rejected(UNKNOWN_MODULE)
        val revoked = if (trusted) current.revokedTrust - key else current.revokedTrust + key
        if (revoked == current.revokedTrust) return Accepted(current.snapshot)
        val entries = current.entries.toMutableMap()
        if (!trusted) {
            entries[key]?.let { entries[key] = it.copy(status = ModuleStatus.BLOCKED) }
        }
        publish(
            reconcile(
                current.copy(
                    entries = entries,
                    revokedTrust = revoked,
                    availableRights = if (trusted) current.availableRights else current.availableRights - key,
                    activeRights = if (trusted) current.activeRights else current.activeRights - key,
                ),
            ),
        )
    }

    fun updateHost(authority: Any, host: RegistryHost, expectedRevision: Long): RegistryResult<RegistrySnapshot> =
        synchronized(lock) {
            if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
            if (expectedRevision != current.snapshot.revision) return Rejected(STALE_REVISION)
            if (host.id != current.snapshot.host.id) return Rejected(INCOMPATIBLE_HOST)
            if (host == current.snapshot.host) return Accepted(current.snapshot)
            publish(reconcile(current.copy(snapshot = current.snapshot.copy(host = host))))
        }

    fun resolve(
        authority: Any,
        request: CapabilityRequest,
        expectedRevision: Long,
    ): RegistryResult<CapabilityMetadata> = synchronized(lock) {
        if (authority !== hostAuthority) return Rejected(UNAUTHORIZED)
        if (expectedRevision != current.snapshot.revision) return Rejected(STALE_REVISION)
        if (!validId(request.id)) return Rejected(UNKNOWN_CAPABILITY)
        val active = current.capabilities[request.id] ?: return Rejected(UNKNOWN_CAPABILITY)
        val capability = active.capability
        if (request.version != capability.version || request.inputSchema != capability.inputSchema ||
            request.outputSchema != capability.outputSchema
        ) return Rejected(CAPABILITY_MISMATCH)
        if (!current.activeRights[active.module].orEmpty().containsAll(capability.permissions)) {
            return Rejected(MISSING_RIGHTS)
        }
        Accepted(CapabilityMetadata(expectedRevision, active.module, capability, active.adapterId))
    }

    private fun planFor(target: ModuleKey): RegistryResult<ActivationPlan> =
        activationFailure(target) ?: Accepted(Plan(this, current.snapshot.revision, target))

    private fun activationFailure(target: ModuleKey): Rejected? {
        val entry = current.entries[target] ?: return Rejected(UNKNOWN_MODULE)
        if (target in current.revokedTrust) return Rejected(UNTRUSTED)
        val proposed = current.snapshot.activeVersions + (target.id to target)
        if (current.snapshot.activeVersions[target.id] == target) return Rejected(ALREADY_ACTIVE)

        val cycle = findCycle(proposed)
        if (cycle != null) return Rejected(DEPENDENCY_CYCLE, cycle)

        val capabilities = mutableSetOf<String>()
        for (key in proposed.values) {
            val candidate = current.entries.getValue(key)
            val manifest = candidate.fixture.manifest
            compatibilityFailure(manifest, current.snapshot.host)?.let { return Rejected(it) }
            for (dependency in manifest.dependencies) {
                dependencyFailure(dependency, proposed, current.entries.keys)?.let { return Rejected(it) }
            }
            for (capability in manifest.capabilities) {
                if (!capabilities.add(capability.id)) return Rejected(CAPABILITY_CONFLICT)
                if (capability.id !in candidate.fixture.adapterIds) return Rejected(MISSING_ADAPTER)
            }
        }
        if (!current.availableRights[target].orEmpty().containsAll(requiredRights(entry.fixture.manifest))) {
            return Rejected(MISSING_RIGHTS)
        }
        return null
    }

    private fun findCycle(proposed: Map<String, ModuleKey>): List<ModuleKey>? {
        val registeredById = current.entries.keys.filterNot { it in current.revokedTrust }.groupBy { it.id }
        val path = mutableListOf<ModuleKey>()
        val onPath = mutableSetOf<ModuleKey>()
        val visited = mutableSetOf<ModuleKey>()

        fun visit(key: ModuleKey): List<ModuleKey>? {
            if (key in onPath) return boundedList(path.dropWhile { it != key } + key, MAX_MODULE_VERSIONS + 1)
            if (!visited.add(key)) return null
            onPath.add(key)
            path.add(key)
            for (dependency in current.entries.getValue(key).fixture.manifest.dependencies) {
                val selected = proposed[dependency.moduleId]
                val candidates = if (selected == null) registeredById[dependency.moduleId].orEmpty() else listOf(selected)
                for (candidate in candidates) {
                    if (candidate.version !in dependency.versions) continue
                    visit(candidate)?.let { return it }
                }
            }
            path.removeAt(path.lastIndex)
            onPath.remove(key)
            return null
        }

        for (key in proposed.values) {
            visit(key)?.let { return it }
        }
        return null
    }

    /** Repeatedly remove affected active entries until every remaining dependency is active. */
    private fun reconcile(candidate: State): State {
        val entries = candidate.entries.toMutableMap()
        val active = entries.filterValues { it.status == ModuleStatus.ACTIVE }.keys.associateBy { it.id }.toMutableMap()
        val rights = candidate.activeRights.toMutableMap()
        while (true) {
            val blocked = active.values.filter { key ->
                val entry = entries.getValue(key)
                key in candidate.revokedTrust ||
                    compatibilityFailure(entry.fixture.manifest, candidate.snapshot.host) != null ||
                    !rights[key].orEmpty().containsAll(requiredRights(entry.fixture.manifest)) ||
                    entry.fixture.manifest.dependencies.any { dependencyFailure(it, active, entries.keys) != null }
            }
            if (blocked.isEmpty()) break
            for (key in blocked) {
                entries[key] = entries.getValue(key).copy(status = ModuleStatus.BLOCKED)
                active.remove(key.id)
                rights.remove(key)
            }
        }
        return candidate.copy(entries = entries, activeRights = rights)
    }

    private fun publish(candidate: State): RegistryResult<RegistrySnapshot> {
        val revision = current.snapshot.revision
        if (revision == Long.MAX_VALUE) return Rejected(REVISION_EXHAUSTED)
        val active = candidate.entries.filterValues { it.status == ModuleStatus.ACTIVE }
        val index = buildMap {
            for ((key, entry) in active) {
                for (capability in entry.fixture.manifest.capabilities) {
                    put(capability.id, ActiveCapability(key, capability, entry.fixture.adapterIds.getValue(capability.id)))
                }
            }
        }
        val snapshot = RegistrySnapshot(
            revision + 1,
            candidate.snapshot.host,
            frozenMap(candidate.entries.mapValues { it.value.status }),
            frozenMap(active.keys.associateBy { it.id }),
        )
        current = candidate.copy(snapshot = snapshot, capabilities = index)
        return Accepted(snapshot)
    }
}

private fun checkedCatalog(host: RegistryHost, fixtures: List<TrustedModuleFixture>): Map<ModuleKey, TrustedModuleFixture> {
    require(validId(host.id))
    val captured = requireNotNull(boundedList(fixtures, MAX_MODULE_VERSIONS))
    val catalog = linkedMapOf<ModuleKey, TrustedModuleFixture>()
    for (fixture in captured) {
        val manifest = requireNotNull(checkedManifest(fixture.manifest))
        require(manifest.host.hostId == host.id && validDigest(fixture.digest))
        val capabilities = manifest.capabilities.map { it.id }.toSet()
        val adapters = linkedMapOf<String, String>()
        for ((capability, adapter) in fixture.adapterIds) {
            require(capability in capabilities && validId(adapter) && capability !in adapters)
            adapters[capability] = adapter
        }
        require(manifest.key !in catalog)
        catalog[manifest.key] = TrustedModuleFixture(manifest, fixture.digest, frozenMap(adapters))
    }
    return frozenMap(catalog)
}

private fun checkedRights(manifest: ModuleManifest, rights: Set<String>): Set<String>? {
    val captured = boundedList(rights, MAX_PERMISSIONS) ?: return null
    if (captured.any { !validId(it) }) return null
    val declared = manifest.permissions.map { it.id }.toSet()
    return if (declared.containsAll(captured)) captured.toSet() else null
}

private fun requiredRights(manifest: ModuleManifest): Set<String> =
    manifest.permissions.filter { it.requiredForActivation }.map { it.id }.toSet()

private fun compatibilityFailure(manifest: ModuleManifest, host: RegistryHost): RegistryFailure? = when {
    manifest.host.hostId != host.id || host.api !in manifest.host.api -> INCOMPATIBLE_HOST
    host.connect !in manifest.connect -> INCOMPATIBLE_CONNECT
    manifest.dependencies.any { it.moduleId == "sunny.core" && host.core !in it.versions } -> INCOMPATIBLE_CORE
    else -> null
}

private fun dependencyFailure(
    dependency: ModuleDependency,
    active: Map<String, ModuleKey>,
    registered: Set<ModuleKey>,
): RegistryFailure? {
    if (dependency.moduleId == "sunny.core") return null
    val selected = active[dependency.moduleId]
    return when {
        selected != null && selected.version in dependency.versions -> null
        selected != null -> INCOMPATIBLE_DEPENDENCY
        registered.any { it.id == dependency.moduleId && it.version in dependency.versions } -> INACTIVE_DEPENDENCY
        registered.any { it.id == dependency.moduleId } -> INCOMPATIBLE_DEPENDENCY
        else -> MISSING_DEPENDENCY
    }
}
