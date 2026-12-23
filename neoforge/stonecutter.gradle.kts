plugins {
    id("dev.kikugie.stonecutter")
    id("net.neoforged.gradle.userdev") version "7.1.39" apply false
}

val requestedNeoForgeVersions = providers.gradleProperty("neoforge.versions")
    .orNull
    ?.split(',')
    ?.map(String::trim)
    ?.filter(String::isNotEmpty)
    ?: listOf("1.20.2", "1.20.5", "1.21.2", "1.21.6", "1.21.8", "1.21.9", "1.21.10", "1.21.11", "26.1", "26.2", "26.3", "26.4", "26.4.1")

stonecutter active requestedNeoForgeVersions.first()

stonecutter parameters {
    constants["loader_fabric"] = false
    constants["loader_forge"] = false
    constants["loader_neoforge"] = true
}
