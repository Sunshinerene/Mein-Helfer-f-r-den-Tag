package de.meinhelfer.sunny.core.registry

import java.util.Collections

/** The stable, numeric subset used by manifest version 1. */
data class RegistryVersion(val major: Int, val minor: Int, val patch: Int) : Comparable<RegistryVersion> {
    init {
        require(major >= 0 && minor >= 0 && patch >= 0)
    }

    override fun compareTo(other: RegistryVersion): Int =
        compareValuesBy(this, other, RegistryVersion::major, RegistryVersion::minor, RegistryVersion::patch)

    override fun toString(): String = "$major.$minor.$patch"

    companion object {
        private val syntax = Regex("(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)")

        fun parse(text: String): RegistryVersion? {
            if (text.length > 32) return null
            val match = syntax.matchEntire(text) ?: return null
            val major = match.groupValues[1].toIntOrNull() ?: return null
            val minor = match.groupValues[2].toIntOrNull() ?: return null
            val patch = match.groupValues[3].toIntOrNull() ?: return null
            return RegistryVersion(major, minor, patch)
        }
    }
}

data class VersionRange(val minimum: RegistryVersion, val maximumExclusive: RegistryVersion) {
    operator fun contains(version: RegistryVersion): Boolean = version >= minimum && version < maximumExclusive

    companion object {
        fun parse(text: String): VersionRange? {
            if (text.length > 68 || !text.startsWith(">=")) return null
            val endpoints = text.drop(2).split(" <")
            if (endpoints.size != 2) return null
            val minimum = RegistryVersion.parse(endpoints[0]) ?: return null
            val maximum = RegistryVersion.parse(endpoints[1]) ?: return null
            return if (minimum < maximum) VersionRange(minimum, maximum) else null
        }
    }
}

data class ModuleKey(val id: String, val version: RegistryVersion)
data class HostCompatibility(val hostId: String, val api: VersionRange)
data class RegistryHost(
    val id: String,
    val api: RegistryVersion,
    val connect: RegistryVersion,
    val core: RegistryVersion,
)

data class ModuleDependency(val moduleId: String, val versions: VersionRange)
data class PermissionRequirement(val id: String, val purpose: String, val requiredForActivation: Boolean)
data class Provenance(val publisherId: String, val sourceRef: String)
enum class CapabilityKind { READ, ACTION }
enum class RegistryDataClass { SYNTHETIC }

data class Capability(
    val id: String,
    val version: Int,
    val inputSchema: String,
    val outputSchema: String,
    val kind: CapabilityKind,
    val dataClass: RegistryDataClass,
    val permissions: List<String>,
)

data class ModuleManifest(
    val manifestVersion: Int,
    val key: ModuleKey,
    val host: HostCompatibility,
    val connect: VersionRange,
    val dependencies: List<ModuleDependency>,
    val capabilities: List<Capability>,
    val permissions: List<PermissionRequirement>,
    val provenance: Provenance,
)

/** A separate host fixture pins the complete descriptor, opaque digest and static adapter IDs. */
data class TrustedModuleFixture(
    val manifest: ModuleManifest,
    val digest: String,
    val adapterIds: Map<String, String>,
)

enum class ModuleStatus { INACTIVE, ACTIVE, BLOCKED }

data class RegistrySnapshot(
    val revision: Long,
    val host: RegistryHost,
    val modules: Map<ModuleKey, ModuleStatus>,
    val activeVersions: Map<String, ModuleKey>,
)

interface ActivationPlan {
    val revision: Long
    val target: ModuleKey
}

data class CapabilityRequest(val id: String, val version: Int, val inputSchema: String, val outputSchema: String)

/** Descriptive metadata only. This object carries no execution authority. */
data class CapabilityMetadata(
    val revision: Long,
    val module: ModuleKey,
    val capability: Capability,
    val adapterId: String,
)

sealed interface RegistryResult<out T> {
    data class Accepted<T>(val value: T) : RegistryResult<T>
    data class Rejected(val reason: RegistryFailure, val cycle: List<ModuleKey> = emptyList()) : RegistryResult<Nothing>
}

enum class RegistryFailure {
    INVALID_MANIFEST,
    UNAUTHORIZED,
    UNTRUSTED,
    VERSION_CONFLICT,
    UNKNOWN_MODULE,
    NOT_ACTIVE,
    ALREADY_ACTIVE,
    NO_ROLLBACK,
    INVALID_PLAN,
    STALE_REVISION,
    REVISION_EXHAUSTED,
    INCOMPATIBLE_HOST,
    INCOMPATIBLE_CONNECT,
    INCOMPATIBLE_CORE,
    MISSING_DEPENDENCY,
    INACTIVE_DEPENDENCY,
    INCOMPATIBLE_DEPENDENCY,
    DEPENDENCY_CYCLE,
    ACTIVE_DEPENDENTS,
    CAPABILITY_CONFLICT,
    MISSING_ADAPTER,
    INVALID_RIGHTS,
    MISSING_RIGHTS,
    UNKNOWN_CAPABILITY,
    CAPABILITY_MISMATCH,
}

internal const val MAX_MODULE_VERSIONS = 128
internal const val MAX_PERMISSIONS = 32
private const val MAX_DEPENDENCIES = 16
private const val MAX_CAPABILITIES = 32

private val identifier = Regex("[a-z0-9]+(?:\\.[a-z0-9]+)*")
private val fixtureToken = Regex("[a-zA-Z0-9._:@/-]+")

internal fun validId(value: String): Boolean =
    value.length in 1..96 && identifier.matches(value)

internal fun validDigest(value: String): Boolean =
    value.length in 1..128 && fixtureToken.matches(value)

private fun validRange(range: VersionRange): Boolean = range.minimum < range.maximumExclusive

/** Captures bounded caller-supplied collections before checking or retaining their contents. */
internal fun checkedManifest(input: ModuleManifest): ModuleManifest? {
    if (input.manifestVersion != 1 ||
        !validId(input.key.id) || input.key.id == "sunny" || input.key.id.startsWith("sunny.") ||
        !validId(input.host.hostId) || !validRange(input.host.api) || !validRange(input.connect) ||
        !validId(input.provenance.publisherId) || !validDigest(input.provenance.sourceRef)
    ) return null

    val dependencies = boundedList(input.dependencies, MAX_DEPENDENCIES) ?: return null
    val permissions = boundedList(input.permissions, MAX_PERMISSIONS) ?: return null
    val capabilities = boundedList(input.capabilities, MAX_CAPABILITIES) ?: return null
    if (dependencies.any { !validId(it.moduleId) || !validRange(it.versions) } ||
        dependencies.distinctBy { it.moduleId }.size != dependencies.size ||
        permissions.any {
            !validId(it.id) || it.purpose.length !in 1..200 ||
                it.purpose.isBlank() || it.purpose.any(Char::isISOControl)
        } ||
        permissions.distinctBy { it.id }.size != permissions.size
    ) return null

    val declared = permissions.map { it.id }.toSet()
    val capturedCapabilities = capabilities.map { capability ->
        val rights = boundedList(capability.permissions, MAX_PERMISSIONS) ?: return null
        if (!validId(capability.id) || !capability.id.startsWith(input.key.id + ".") ||
            capability.version <= 0 || !validId(capability.inputSchema) || !validId(capability.outputSchema) ||
            rights.any { !validId(it) } || rights.toSet().size != rights.size || !declared.containsAll(rights)
        ) return null
        capability.copy(permissions = rights)
    }
    if (capturedCapabilities.distinctBy { it.id }.size != capturedCapabilities.size) return null
    return input.copy(
        dependencies = dependencies,
        permissions = permissions,
        capabilities = Collections.unmodifiableList(capturedCapabilities),
    )
}

internal fun <T> boundedList(values: Collection<T>, limit: Int): List<T>? {
    val copy = values.asSequence().take(limit + 1).toList()
    return if (copy.size <= limit) Collections.unmodifiableList(copy) else null
}

internal fun <K, V> frozenMap(values: Map<K, V>): Map<K, V> =
    Collections.unmodifiableMap(LinkedHashMap(values))
