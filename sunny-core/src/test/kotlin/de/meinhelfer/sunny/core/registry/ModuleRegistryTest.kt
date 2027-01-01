package de.meinhelfer.sunny.core.registry

import de.meinhelfer.sunny.core.registry.RegistryFailure.*
import de.meinhelfer.sunny.core.registry.RegistryResult.Accepted
import de.meinhelfer.sunny.core.registry.RegistryResult.Rejected
import org.junit.Assert.*
import org.junit.Test
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class ModuleRegistryTest {
    private val v1 = RegistryVersion(1, 0, 0)
    private val v2 = RegistryVersion(2, 0, 0)
    private val v3 = RegistryVersion(3, 0, 0)
    private val firstMajor = VersionRange(v1, v2)
    private val firstTwoMajors = VersionRange(v1, v3)
    private val host = RegistryHost("meinhelfer.fixture", v1, v1, v1)
    private val required = PermissionRequirement("fixture.read", "Read synthetic fixture", true)
    private val optional = PermissionRequirement("fixture.extra", "Read extra synthetic fixture", false)

    @Test fun registersBothHostExamplesInactive() {
        val meinhelfer = module(
            "meinhelfer", permissions = listOf(required), capabilities = listOf(
                capability("meinhelfer.today.tasks", listOf(required.id)),
            ), dependencies = listOf(ModuleDependency("sunny.core", firstMajor)),
        )
        val dawHost = RegistryHost("daw.fixture", v2, v1, v1)
        val daw = module(
            "daw", permissions = listOf(optional), capabilities = listOf(
                capability("daw.project.tracks", listOf(optional.id)),
            ), dependencies = listOf(ModuleDependency("sunny.core", firstMajor)),
        ).copy(host = HostCompatibility(dawHost.id, VersionRange(v2, v3)))
        for ((fixtureHost, manifest) in listOf(host to meinhelfer, dawHost to daw)) {
            val rig = Rig(listOf(fixture(manifest)), fixtureHost)
            val snapshot = rig.register(manifest).value()
            assertEquals(mapOf(manifest.key to ModuleStatus.INACTIVE), snapshot.modules)
            assertEquals(emptyMap<String, ModuleKey>(), snapshot.activeVersions)
            rig.resolve(manifest.capabilities.single()).rejects(UNKNOWN_CAPABILITY)
        }
    }

    @Test fun rejectsUnknownManifestVersionBeforeTrust() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        rig.register(manifest.copy(manifestVersion = 2)).rejects(INVALID_MANIFEST)
        assertEquals(0L, rig.revision)
    }

    @Test fun registrationIsIdempotentForExactDescriptorAndDigest() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        val first = rig.register(manifest).value()
        assertSame(first, rig.register(manifest).value())
        assertSame(first, rig.registry.snapshot())
    }

    @Test fun rejectsConflictingDigestAtSameVersion() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        val first = rig.register(manifest).value()
        rig.registry.register(rig.authority, manifest, "different.digest").rejects(VERSION_CONFLICT)
        assertSame(first, rig.registry.snapshot())
    }

    @Test fun digestMustMatchEvenOnFirstRegistration() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        rig.registry.register(rig.authority, manifest, "different.digest").rejects(UNTRUSTED)
        assertTrue(rig.registry.snapshot().modules.isEmpty())
    }

    @Test fun rejectsDuplicateCapabilityIds() {
        val capability = capability("fixture.a.read")
        val manifest = module("fixture.a", capabilities = listOf(capability, capability.copy(version = 2)))
        rig().register(manifest).rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsCapabilitiesOutsideTheirNamespace() {
        val manifest = module("fixture.a", capabilities = listOf(capability("fixture.ab.read")))
        rig().register(manifest).rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsReservedPlatformIdentity() {
        val rig = rig()
        rig.register(module("sunny.core")).rejects(INVALID_MANIFEST)
        rig.register(module("sunny")).rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsInvalidIdentifiersSchemasAndCapabilityVersions() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        rig.register(manifest.copy(key = ModuleKey("fixture..a", v1))).rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(capabilities = listOf(capability("fixture.a.read").copy(inputSchema = "Bad"))))
            .rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(capabilities = listOf(capability("fixture.a.read").copy(version = 0))))
            .rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsDuplicateDependencyDeclarations() {
        val dep = ModuleDependency("fixture.b", firstMajor)
        val manifest = module("fixture.a", dependencies = listOf(dep, dep.copy(versions = firstTwoMajors)))
        rig().register(manifest).rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsDuplicatePermissionDeclarationsAndReferences() {
        val rig = rig()
        val capability = capability("fixture.a.read", listOf(required.id, required.id))
        rig.register(module("fixture.a", permissions = listOf(required, required.copy(requiredForActivation = false))))
            .rejects(INVALID_MANIFEST)
        rig.register(module("fixture.a", permissions = listOf(required), capabilities = listOf(capability)))
            .rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsUndeclaredCapabilityPermission() {
        val manifest = module("fixture.a", capabilities = listOf(capability("fixture.a.read", listOf(required.id))))
        rig().register(manifest).rejects(INVALID_MANIFEST)
    }

    @Test fun rejectsOversizedFieldsAndCollections() {
        val rig = rig()
        val manifest = module("fixture.a")
        val tooManyDeps = List(17) { ModuleDependency("fixture.dep$it", firstMajor) }
        val tooManyCaps = List(33) { capability("fixture.a.cap$it") }
        val tooManyRights = List(33) { required.copy(id = "fixture.right$it") }
        rig.register(module("a".repeat(97))).rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(dependencies = tooManyDeps)).rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(capabilities = tooManyCaps)).rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(permissions = tooManyRights)).rejects(INVALID_MANIFEST)
        rig.register(manifest.copy(permissions = listOf(required.copy(purpose = "a".repeat(201)))))
            .rejects(INVALID_MANIFEST)
        rig.registry.register(rig.authority, manifest, "a".repeat(129)).rejects(INVALID_MANIFEST)
        assertEquals(0L, rig.revision)
    }

    @Test fun trustedCatalogRejectsAmbiguousOrOversizedConfiguration() {
        val fixture = fixture(module("fixture.a"))
        assertThrows(IllegalArgumentException::class.java) { Rig(listOf(fixture, fixture)) }
        val many = List(129) { fixture(module("fixture.m$it")) }
        assertThrows(IllegalArgumentException::class.java) { Rig(many) }
    }

    @Test fun parsesOnlyBoundedStableNumericVersions() {
        assertEquals(v1, RegistryVersion.parse("1.0.0"))
        assertEquals(RegistryVersion(Int.MAX_VALUE, Int.MAX_VALUE, Int.MAX_VALUE),
            RegistryVersion.parse("2147483647.2147483647.2147483647"))
        for (text in listOf("01.0.0", "1.0", "1.0.0\n", "1.0.0-alpha", "1.0.0+build", "-1.0.0",
            "2147483648.0.0", "9".repeat(2000) + ".0.0")) {
            assertNull(text, RegistryVersion.parse(text))
        }
    }

    @Test fun rangesCompareNumericallyWithExclusiveUpperBound() {
        val range = requireNotNull(VersionRange.parse(">=1.2.0 <1.11.0"))
        assertTrue(RegistryVersion(1, 2, 0) in range)
        assertTrue(RegistryVersion(1, 10, 0) in range)
        assertFalse(RegistryVersion(1, 1, 99) in range)
        assertFalse(RegistryVersion(1, 11, 0) in range)
        assertNull(VersionRange.parse(">=1.0.0 <1.0.0"))
        assertNull(VersionRange.parse(">=2.0.0 <1.0.0"))
        assertNull(VersionRange.parse(">=1.0.0 <=2.0.0"))
        assertNull(VersionRange.parse(">=1.0.0  <2.0.0"))
        val manifest = module("fixture.a").copy(connect = VersionRange(v1, v1))
        rig().register(manifest).rejects(INVALID_MANIFEST)
    }

    @Test fun hostUpperBoundRejectsWithoutChangingState() {
        val manifest = module("fixture.a")
        val rig = Rig(listOf(fixture(manifest)), host.copy(api = v2))
        val inactive = rig.register(manifest).value()
        rig.plan(manifest).rejects(INCOMPATIBLE_HOST)
        assertSame(inactive, rig.registry.snapshot())
    }

    @Test fun rejectsIncompatibleConnectIndependentlyOfHostApi() {
        val manifest = module("fixture.a")
        val rig = Rig(listOf(fixture(manifest)), host.copy(connect = v2))
        rig.register(manifest).value()
        rig.plan(manifest).rejects(INCOMPATIBLE_CONNECT)
    }

    @Test fun checksPlatformDependencyAgainstHostReportedCoreVersion() {
        val manifest = module("fixture.a", dependencies = listOf(ModuleDependency("sunny.core", firstMajor)))
        val rig = rig(manifest)
        rig.register(manifest).value()
        rig.plan(manifest).value()
        rig.updateHost(host.copy(core = v2)).value()
        rig.plan(manifest).rejects(INCOMPATIBLE_CORE)
    }

    @Test fun distinguishesMissingInactiveAndIncompatibleDependencies() {
        val a = module("fixture.a", dependencies = listOf(ModuleDependency("fixture.b", firstMajor)))
        val b = module("fixture.b")
        val wrong = module("fixture.b", v2)
        val rig = rig(a, b, wrong)
        rig.register(a).value()
        rig.plan(a).rejects(MISSING_DEPENDENCY)
        rig.register(wrong).value()
        rig.plan(a).rejects(INCOMPATIBLE_DEPENDENCY)
        rig.register(b).value()
        rig.plan(a).rejects(INACTIVE_DEPENDENCY)
        assertTrue(rig.registry.snapshot().activeVersions.isEmpty())
        rig.activate(b)
        rig.activate(a)
        assertEquals(setOf(a.key.id, b.key.id), rig.registry.snapshot().activeVersions.keys)
    }

    @Test fun reportsCycleThroughInactiveCandidatesBeforeMissingDependency() {
        val a = module("fixture.a", dependencies = listOf(
            ModuleDependency("fixture.missing", firstMajor), ModuleDependency("fixture.b", firstMajor),
        ))
        val b = module("fixture.b", dependencies = listOf(ModuleDependency("fixture.a", firstMajor)))
        val rig = rig(a, b)
        rig.registerAll(a, b)
        val before = rig.registry.snapshot()
        assertEquals(listOf(a.key, b.key, a.key), rig.plan(a).rejects(DEPENDENCY_CYCLE).cycle)
        assertSame(before, rig.registry.snapshot())
    }

    @Test fun reportsVersionMatchingSelfCycle() {
        val manifest = module("fixture.a", dependencies = listOf(ModuleDependency("fixture.a", firstMajor)))
        val rig = rig(manifest)
        rig.register(manifest).value()
        assertEquals(listOf(manifest.key, manifest.key), rig.plan(manifest).rejects(DEPENDENCY_CYCLE).cycle)
    }

    @Test fun cycleDetectionIgnoresInactiveCandidatesOutsideVersionRange() {
        val a = module("fixture.a", dependencies = listOf(ModuleDependency("fixture.b", firstMajor)))
        val b = module("fixture.b", v2, dependencies = listOf(ModuleDependency("fixture.a", firstMajor)))
        val rig = rig(a, b)
        rig.registerAll(a, b)
        rig.plan(a).rejects(INCOMPATIBLE_DEPENDENCY)
    }

    @Test fun rejectsCollisionBetweenNestedActiveNamespaces() {
        val shared = capability("fixture.a.child.read")
        val a = module("fixture.a", capabilities = listOf(shared))
        val child = module("fixture.a.child", capabilities = listOf(shared))
        val rig = rig(a, child)
        rig.registerAll(a, child)
        rig.activate(a)
        val before = rig.registry.snapshot()
        rig.plan(child).rejects(CAPABILITY_CONFLICT)
        assertEquals(a.key, rig.resolve(shared).value().module)
        assertSame(before, rig.registry.snapshot())
    }

    @Test fun mandatoryRightsRequireBothEligibilityAndExplicitApproval() {
        val manifest = rightsModule("fixture.a", required)
        val rig = rig(manifest)
        val inactive = rig.register(manifest).value()
        rig.plan(manifest).rejects(MISSING_RIGHTS)
        assertSame(inactive, rig.registry.snapshot())
        rig.rights(manifest, required.id).value()
        val plan = rig.plan(manifest).value()
        val before = rig.registry.snapshot()
        rig.apply(plan).rejects(MISSING_RIGHTS)
        assertSame(before, rig.registry.snapshot())
        rig.apply(plan, required.id).value()
        assertEquals(manifest.key, rig.resolve(manifest.capabilities.single()).value().module)
    }

    @Test fun rejectsUndeclaredAndIneligibleRights() {
        val manifest = rightsModule("fixture.a", optional)
        val rig = rig(manifest)
        rig.register(manifest).value()
        val before = rig.registry.snapshot()
        rig.rights(manifest, "fixture.unknown").rejects(INVALID_RIGHTS)
        rig.apply(rig.plan(manifest).value(), optional.id).rejects(INVALID_RIGHTS)
        assertSame(before, rig.registry.snapshot())
    }

    @Test fun optionalRightDenialDoesNotBlockActivation() {
        val manifest = rightsModule("fixture.a", optional)
        val rig = rig(manifest)
        rig.register(manifest).value()
        rig.activate(manifest)
        rig.resolve(manifest.capabilities.single()).rejects(MISSING_RIGHTS)
        assertEquals(ModuleStatus.ACTIVE, rig.registry.snapshot().modules[manifest.key])
    }

    @Test fun optionalRevocationGatesOnlyAffectedCapabilitiesAndCannotRestoreOldApproval() {
        val unrestricted = capability("fixture.a.status")
        val guarded = capability("fixture.a.read", listOf(optional.id))
        val manifest = module("fixture.a", capabilities = listOf(guarded, unrestricted), permissions = listOf(optional))
        val rig = rig(manifest)
        rig.register(manifest).value()
        rig.rights(manifest, optional.id).value()
        rig.activate(manifest, optional.id)
        rig.resolve(guarded).value()
        rig.rights(manifest).value()
        rig.resolve(guarded).rejects(MISSING_RIGHTS)
        rig.resolve(unrestricted).value()
        rig.rights(manifest, optional.id).value()
        rig.resolve(guarded).rejects(MISSING_RIGHTS)
        assertEquals(ModuleStatus.ACTIVE, rig.registry.snapshot().modules[manifest.key])
    }

    @Test fun metadataResolutionRejectsWrongVersionAndSchemaIds() {
        val cap = capability("fixture.a.read")
        val manifest = module("fixture.a", capabilities = listOf(cap))
        val rig = rig(manifest)
        rig.register(manifest).value()
        val active = rig.activate(manifest)
        val request = request(cap)
        val result = rig.resolve(cap).value()
        assertEquals(CapabilityMetadata(active.revision, manifest.key, cap, "adapter.0"), result)
        for (mismatch in listOf(request.copy(version = 2), request.copy(inputSchema = "fixture.wrong"),
            request.copy(outputSchema = "fixture.wrong"))) {
            rig.registry.resolve(rig.authority, mismatch, rig.revision).rejects(CAPABILITY_MISMATCH)
        }
        rig.registry.resolve(rig.authority, request.copy(id = "fixture.unknown"), rig.revision)
            .rejects(UNKNOWN_CAPABILITY)
    }

    @Test fun unconfirmedProvenanceAndAlteredContentWithSameDigestAreRejected() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        rig.register(module("fixture.unknown")).rejects(UNTRUSTED)
        rig.register(manifest.copy(provenance = Provenance("fixture.other", manifest.provenance.sourceRef)))
            .rejects(UNTRUSTED)
        rig.register(manifest.copy(capabilities = listOf(capability("fixture.a.read").copy(kind = CapabilityKind.ACTION))))
            .rejects(UNTRUSTED)
        assertEquals(0L, rig.revision)
    }

    @Test fun missingStaticAdapterPreventsActivation() {
        val manifest = module("fixture.a")
        val rig = Rig(listOf(fixture(manifest).copy(adapterIds = emptyMap())))
        val inactive = rig.register(manifest).value()
        rig.plan(manifest).rejects(MISSING_ADAPTER)
        assertSame(inactive, rig.registry.snapshot())
    }

    @Test fun callerCannotSubstituteTheirOwnAdapterMapAfterConstruction() {
        val manifest = module("fixture.a")
        val cap = manifest.capabilities.single()
        val adapters = linkedMapOf(cap.id to "fixture.adapter")
        val rig = Rig(listOf(fixture(manifest).copy(adapterIds = adapters)))
        adapters[cap.id] = "fixture.attacker"
        rig.register(manifest).value()
        rig.activate(manifest)
        assertEquals("fixture.adapter", rig.resolve(cap).value().adapterId)
    }

    @Test fun revokedRightMakesPlanAndPriorResolutionStale() {
        val current = rightsModule("fixture.a", required)
        val target = module("fixture.b")
        val rig = rig(current, target)
        rig.registerAll(current, target)
        rig.rights(current, required.id).value()
        rig.activate(current, required.id)
        val previous = rig.resolve(current.capabilities.single()).value()
        val plan = rig.plan(target).value()
        val revoked = rig.rights(current).value()
        rig.apply(plan).rejects(STALE_REVISION)
        rig.resolve(current.capabilities.single(), previous.revision).rejects(STALE_REVISION)
        rig.resolve(current.capabilities.single()).rejects(UNKNOWN_CAPABILITY)
        assertSame(revoked, rig.registry.snapshot())
    }

    @Test fun regularDeactivationRejectsActiveDependentsButRevocationBlocksTransitively() {
        val a = rightsModule("fixture.a", required)
        val b = module("fixture.b", dependencies = listOf(ModuleDependency(a.key.id, firstMajor)))
        val c = module("fixture.c", dependencies = listOf(ModuleDependency(b.key.id, firstMajor)))
        val unrelated = module("fixture.unrelated")
        val rig = rig(a, b, c, unrelated)
        rig.registerAll(a, b, c, unrelated)
        rig.rights(a, required.id).value()
        rig.activate(a, required.id)
        rig.activate(b)
        rig.activate(c)
        val before = rig.activate(unrelated)
        rig.deactivate(a).rejects(ACTIVE_DEPENDENTS)
        assertSame(before, rig.registry.snapshot())
        val after = rig.rights(a).value()
        assertEquals(before.revision + 1, after.revision)
        assertEquals(mapOf(unrelated.key.id to unrelated.key), after.activeVersions)
        for (blocked in listOf(a, b, c)) {
            assertEquals(ModuleStatus.BLOCKED, after.modules[blocked.key])
            rig.resolve(blocked.capabilities.single()).rejects(UNKNOWN_CAPABILITY)
        }
        rig.resolve(unrelated.capabilities.single()).value()
    }

    @Test fun deactivationDiscardsActiveApprovalAndRemovesCapability() {
        val manifest = rightsModule("fixture.a", required)
        val rig = rig(manifest)
        rig.register(manifest).value()
        rig.rights(manifest, required.id).value()
        val active = rig.activate(manifest, required.id)
        val deactivated = rig.deactivate(manifest).value()
        assertEquals(active.revision + 1, deactivated.revision)
        assertEquals(ModuleStatus.INACTIVE, deactivated.modules[manifest.key])
        rig.resolve(manifest.capabilities.single()).rejects(UNKNOWN_CAPABILITY)
        rig.apply(rig.plan(manifest).value()).rejects(MISSING_RIGHTS)
    }

    @Test fun trustRevocationBlocksDependentsAndRestorationRequiresFreshApproval() {
        val a = rightsModule("fixture.a", required)
        val b = module("fixture.b", dependencies = listOf(ModuleDependency(a.key.id, firstMajor)))
        val rig = rig(a, b)
        rig.registerAll(a, b)
        rig.rights(a, required.id).value()
        rig.activate(a, required.id)
        val before = rig.activate(b)
        val revoked = rig.trust(a, false).value()
        assertEquals(before.revision + 1, revoked.revision)
        assertEquals(listOf(ModuleStatus.BLOCKED, ModuleStatus.BLOCKED), revoked.modules.values.toList())
        rig.register(a).rejects(UNTRUSTED)
        rig.plan(a).rejects(UNTRUSTED)
        rig.rights(a, required.id).rejects(UNTRUSTED)
        val restored = rig.trust(a, true).value()
        assertTrue(restored.activeVersions.isEmpty())
        rig.plan(a).rejects(MISSING_RIGHTS)
        rig.rights(a, required.id).value()
        rig.activate(a, required.id)
        assertEquals(ModuleStatus.BLOCKED, rig.registry.snapshot().modules[b.key])
        rig.activate(b)
    }

    @Test fun incompatibleHostBlocksTransitivelyAndRecoveryDoesNotReactivate() {
        val a = module("fixture.a")
        val b = module("fixture.b", dependencies = listOf(ModuleDependency(a.key.id, firstMajor)))
            .copy(host = HostCompatibility(host.id, firstTwoMajors))
        val rig = rig(a, b)
        rig.registerAll(a, b)
        rig.activate(a)
        val before = rig.activate(b)
        val after = rig.updateHost(host.copy(api = v2)).value()
        assertEquals(before.revision + 1, after.revision)
        assertEquals(mapOf(a.key to ModuleStatus.BLOCKED, b.key to ModuleStatus.BLOCKED), after.modules)
        assertTrue(after.activeVersions.isEmpty())
        val restored = rig.updateHost(host).value()
        assertEquals(after.modules, restored.modules)
        assertTrue(restored.activeVersions.isEmpty())
        rig.plan(b).rejects(INACTIVE_DEPENDENCY)
    }

    @Test fun hostIdentityCannotBeSwapped() {
        val rig = rig()
        val before = rig.registry.snapshot()
        rig.updateHost(host.copy(id = "daw.fixture")).rejects(INCOMPATIBLE_HOST)
        assertSame(before, rig.registry.snapshot())
    }

    @Test fun failedUpgradePreservesOldCapabilityAndSuccessfulUpgradePublishesOnce() {
        val a = rightsModule("fixture.a", required)
        val newRight = required.copy(id = "fixture.new")
        val newCapability = capability("fixture.a.read", listOf(newRight.id)).copy(version = 2)
        val newer = module("fixture.a", v2, capabilities = listOf(newCapability), permissions = listOf(newRight))
        val rig = Rig(listOf(fixture(a), fixture(newer).copy(adapterIds = mapOf(newCapability.id to "adapter.next"))))
        rig.registerAll(a, newer)
        rig.rights(a, required.id).value()
        val before = rig.activate(a, required.id)
        rig.plan(newer).rejects(MISSING_RIGHTS)
        assertSame(before, rig.registry.snapshot())
        rig.rights(newer, newRight.id).value()
        val plan = rig.plan(newer).value()
        rig.apply(plan).rejects(MISSING_RIGHTS)
        assertEquals(a.key, rig.resolve(a.capabilities.single()).value().module)
        val after = rig.apply(plan, newRight.id).value()
        assertEquals(plan.revision + 1, after.revision)
        assertEquals(mapOf(a.key.id to newer.key), after.activeVersions)
        assertEquals(ModuleStatus.INACTIVE, after.modules[a.key])
        rig.resolve(a.capabilities.single()).rejects(CAPABILITY_MISMATCH)
        assertEquals("adapter.next", rig.resolve(newCapability).value().adapterId)
    }

    @Test fun upgradeChecksAlreadyActiveDependentsAgainstProposedVersion() {
        val a = module("fixture.a")
        val newer = module("fixture.a", v2)
        val b = module("fixture.b", dependencies = listOf(ModuleDependency(a.key.id, firstMajor)))
        val rig = rig(a, newer, b)
        rig.registerAll(a, newer, b)
        rig.activate(a)
        val before = rig.activate(b)
        rig.plan(newer).rejects(INCOMPATIBLE_DEPENDENCY)
        assertSame(before, rig.registry.snapshot())
    }

    @Test fun rollbackRevalidatesRevokedRightsAndRequiresFreshExplicitApproval() {
        val a = rightsModule("fixture.a", required)
        val newer = module("fixture.a", v2)
        val rig = rig(a, newer)
        rig.registerAll(a, newer)
        rig.rights(a, required.id).value()
        rig.activate(a, required.id)
        rig.activate(newer)
        val rollback = rig.rollback(a).value()
        val before = rig.rights(a).value()
        rig.apply(rollback, required.id).rejects(STALE_REVISION)
        rig.rollback(a).rejects(MISSING_RIGHTS)
        assertSame(before, rig.registry.snapshot())
        rig.rights(a, required.id).value()
        val fresh = rig.rollback(a).value()
        rig.apply(fresh).rejects(MISSING_RIGHTS)
        val after = rig.apply(fresh, required.id).value()
        assertEquals(fresh.revision + 1, after.revision)
        assertEquals(mapOf(a.key.id to a.key), after.activeVersions)
        assertEquals(ModuleStatus.INACTIVE, after.modules[newer.key])
        assertEquals(a.key, rig.resolve(a.capabilities.single()).value().module)
    }

    @Test fun rollbackRechecksHostCompatibilityForPreviousVersion() {
        val a = module("fixture.a")
        val newer = module("fixture.a", v2).copy(host = HostCompatibility(host.id, firstTwoMajors))
        val rig = rig(a, newer)
        rig.registerAll(a, newer)
        rig.activate(a)
        rig.activate(newer)
        val before = rig.updateHost(host.copy(api = v2)).value()
        rig.rollback(a).rejects(INCOMPATIBLE_HOST)
        assertEquals(newer.key, before.activeVersions[a.key.id])
        assertSame(before, rig.registry.snapshot())
        rig.updateHost(host).value()
        rig.apply(rig.rollback(a).value()).value()
        assertEquals(a.key, rig.registry.snapshot().activeVersions[a.key.id])
    }

    @Test fun rollbackRequiresAnActuallyDisplacedVersion() {
        val current = module("fixture.a")
        val other = module("fixture.a", v2)
        val rig = rig(current, other)
        rig.registerAll(current, other)
        rig.rollback(current).rejects(NOT_ACTIVE)
        rig.activate(current)
        rig.rollback(current).rejects(NO_ROLLBACK)
    }

    @Test fun unauthenticatedProposalCannotRegisterActivateAlterPolicyOrResolve() {
        val manifest = module("fixture.a", capabilities = listOf(capability("fixture.a.action").copy(kind = CapabilityKind.ACTION)))
        val rig = rig(manifest)
        val claimedGrant = "grant:fixture.a.action"
        rig.registry.register(claimedGrant, manifest, digest(manifest)).rejects(UNAUTHORIZED)
        rig.register(manifest).value()
        val plan = rig.plan(manifest).value()
        val before = rig.registry.snapshot()
        rig.registry.planActivation(claimedGrant, manifest.key).rejects(UNAUTHORIZED)
        rig.registry.planRollback(claimedGrant, manifest.key.id).rejects(UNAUTHORIZED)
        rig.registry.activate(claimedGrant, plan, emptySet()).rejects(UNAUTHORIZED)
        rig.registry.setAvailableRights(claimedGrant, manifest.key, emptySet(), rig.revision).rejects(UNAUTHORIZED)
        rig.registry.setTrust(claimedGrant, manifest.key, false, rig.revision).rejects(UNAUTHORIZED)
        rig.registry.updateHost(claimedGrant, host.copy(api = v2), rig.revision).rejects(UNAUTHORIZED)
        assertSame(before, rig.registry.snapshot())
        val active = rig.apply(plan).value()
        rig.registry.deactivate(claimedGrant, manifest.key.id, rig.revision).rejects(UNAUTHORIZED)
        rig.registry.resolve(claimedGrant, request(manifest.capabilities.single()), rig.revision).rejects(UNAUTHORIZED)
        assertSame(active, rig.registry.snapshot())
    }

    @Test fun rejectsForeignAndFabricatedPlansAtMatchingRevision() {
        val manifest = module("fixture.a")
        val first = rig(manifest)
        val second = rig(manifest)
        first.register(manifest).value()
        val before = second.register(manifest).value()
        second.apply(first.plan(manifest).value()).rejects(INVALID_PLAN)
        val forged = object : ActivationPlan {
            override val revision = before.revision
            override val target = manifest.key
        }
        second.apply(forged).rejects(INVALID_PLAN)
        assertSame(before, second.registry.snapshot())
    }

    @Test fun staleDeactivationAndPolicyWritesHaveNoEffect() {
        val manifest = module("fixture.a")
        val rig = rig(manifest)
        val registered = rig.register(manifest).value()
        val active = rig.activate(manifest)
        rig.registry.deactivate(rig.authority, manifest.key.id, registered.revision).rejects(STALE_REVISION)
        rig.registry.setTrust(rig.authority, manifest.key, false, registered.revision).rejects(STALE_REVISION)
        rig.registry.setAvailableRights(rig.authority, manifest.key, emptySet(), registered.revision).rejects(STALE_REVISION)
        rig.registry.updateHost(rig.authority, host.copy(core = v2), registered.revision).rejects(STALE_REVISION)
        assertSame(active, rig.registry.snapshot())
    }

    @Test fun snapshotsAndResolvedMetadataAreImmutableAndDetachedFromCallerInputs() {
        val permissionIds = mutableListOf(optional.id)
        val capabilities = mutableListOf(capability("fixture.a.read", permissionIds))
        val manifest = module("fixture.a", capabilities = capabilities, permissions = listOf(optional))
        val rig = rig(manifest)
        val inactive = rig.register(manifest).value()
        val eligible = mutableSetOf(optional.id)
        rig.registry.setAvailableRights(rig.authority, manifest.key, eligible, rig.revision).value()
        eligible.clear()
        val approved = mutableSetOf(optional.id)
        val active = rig.registry.activate(rig.authority, rig.plan(manifest).value(), approved).value()
        approved.clear()
        val cap = capabilities.single()
        capabilities.clear()
        permissionIds.clear()

        assertEquals(ModuleStatus.INACTIVE, inactive.modules[manifest.key])
        assertTrue(inactive.activeVersions.isEmpty())
        assertThrows(UnsupportedOperationException::class.java) {
            (active.modules as MutableMap<ModuleKey, ModuleStatus>).clear()
        }
        assertThrows(UnsupportedOperationException::class.java) {
            (active.activeVersions as MutableMap<String, ModuleKey>).clear()
        }
        val metadata = rig.resolve(cap).value()
        assertEquals(listOf(optional.id), metadata.capability.permissions)
        assertThrows(UnsupportedOperationException::class.java) {
            (metadata.capability.permissions as MutableList<String>).clear()
        }
    }

    @Test fun concurrentPlansOfSameRevisionHaveExactlyOneWinner() {
        val a = module("fixture.a")
        val b = module("fixture.b")
        val rig = rig(a, b)
        rig.registerAll(a, b)
        val before = rig.registry.snapshot()
        val ready = CountDownLatch(2)
        val start = CountDownLatch(1)
        val executor = Executors.newFixedThreadPool(2)
        try {
            val tasks = listOf(a, b).map { manifest ->
                executor.submit<RegistryResult<RegistrySnapshot>> {
                    val plan = rig.plan(manifest).value()
                    ready.countDown()
                    check(start.await(10, TimeUnit.SECONDS))
                    rig.apply(plan)
                }
            }
            assertTrue(ready.await(10, TimeUnit.SECONDS))
            start.countDown()
            val results = tasks.map { it.get(10, TimeUnit.SECONDS) }
            val winner = results.filterIsInstance<Accepted<RegistrySnapshot>>().single().value
            assertEquals(Rejected(STALE_REVISION), results.filterIsInstance<Rejected>().single())
            assertSame(winner, rig.registry.snapshot())
            assertEquals(before.revision + 1, winner.revision)
            assertEquals(1, winner.activeVersions.size)
            assertTrue(before.activeVersions.isEmpty())
        } finally {
            start.countDown()
            executor.shutdownNow()
        }
    }

    private fun capability(id: String, rights: List<String> = emptyList()) =
        Capability(id, 1, "fixture.input.v1", "fixture.output.v1", CapabilityKind.READ, RegistryDataClass.SYNTHETIC, rights)

    private fun module(
        id: String,
        version: RegistryVersion = v1,
        dependencies: List<ModuleDependency> = emptyList(),
        capabilities: List<Capability> = listOf(capability("$id.read")),
        permissions: List<PermissionRequirement> = emptyList(),
    ) = ModuleManifest(
        1, ModuleKey(id, version), HostCompatibility(host.id, firstMajor), firstMajor, dependencies, capabilities,
        permissions, Provenance("fixture.publisher", "fixture:$id@$version"),
    )

    private fun rightsModule(id: String, permission: PermissionRequirement) =
        module(id, capabilities = listOf(capability("$id.read", listOf(permission.id))), permissions = listOf(permission))

    private fun digest(manifest: ModuleManifest) = "opaque:${manifest.key.id}@${manifest.key.version}"

    private fun fixture(manifest: ModuleManifest) = TrustedModuleFixture(
        manifest, digest(manifest), manifest.capabilities.mapIndexed { index, cap -> cap.id to "adapter.$index" }.toMap(),
    )

    private fun request(cap: Capability) = CapabilityRequest(cap.id, cap.version, cap.inputSchema, cap.outputSchema)

    private fun rig(vararg manifests: ModuleManifest) = Rig(manifests.map(::fixture))

    private inner class Rig(fixtures: List<TrustedModuleFixture>, fixtureHost: RegistryHost = host) {
        val authority = Any()
        val registry = ModuleRegistry(fixtureHost, authority, fixtures)
        val revision get() = registry.snapshot().revision

        fun register(manifest: ModuleManifest) = registry.register(authority, manifest, digest(manifest))
        fun registerAll(vararg manifests: ModuleManifest) = manifests.forEach { register(it).value() }
        fun plan(manifest: ModuleManifest) = registry.planActivation(authority, manifest.key)
        fun rollback(manifest: ModuleManifest) = registry.planRollback(authority, manifest.key.id)
        fun apply(plan: ActivationPlan, vararg rights: String) = registry.activate(authority, plan, rights.toSet())
        fun activate(manifest: ModuleManifest, vararg rights: String) = apply(plan(manifest).value(), *rights).value()
        fun deactivate(manifest: ModuleManifest) = registry.deactivate(authority, manifest.key.id, revision)
        fun rights(manifest: ModuleManifest, vararg rights: String) =
            registry.setAvailableRights(authority, manifest.key, rights.toSet(), revision)

        fun trust(manifest: ModuleManifest, trusted: Boolean) =
            registry.setTrust(authority, manifest.key, trusted, revision)

        fun updateHost(host: RegistryHost) = registry.updateHost(authority, host, revision)
        fun resolve(cap: Capability, atRevision: Long = revision) = registry.resolve(authority, request(cap), atRevision)
    }

    private fun <T> RegistryResult<T>.value(): T =
        (this as? Accepted<T>)?.value ?: throw AssertionError("Expected success, got $this")

    private fun RegistryResult<*>.rejects(reason: RegistryFailure): Rejected {
        val rejected = this as? Rejected ?: throw AssertionError("Expected $reason, got $this")
        assertEquals(reason, rejected.reason)
        return rejected
    }
}
