import org.gradle.api.artifacts.repositories.PasswordCredentials
import org.gradle.api.file.DuplicatesStrategy
import org.gradle.authentication.http.BasicAuthentication
import org.gradle.jvm.tasks.Jar

plugins {
    `maven-publish`
    id("net.fabricmc.fabric-loom") apply false
    id("net.fabricmc.fabric-loom-remap") apply false
    id("me.modmuss50.mod-publish-plugin")
}

val isUnobfuscatedVersion = stonecutter.eval(stonecutter.current.version, ">=26.1")
val usesModrinthModDependencies = stonecutter.eval(stonecutter.current.version, ">=26.3") ||
        stonecutter.current.version == "1.21.11" || stonecutter.current.version == "1.19.3"
val usesJava8Runtime = stonecutter.eval(stonecutter.current.version, "<1.17")

apply(plugin = if (isUnobfuscatedVersion) "net.fabricmc.fabric-loom" else "net.fabricmc.fabric-loom-remap")

version = "${property("mod.version")}+${stonecutter.current.version}-fabric"
base.archivesName = property("mod.id") as String

val syncSharedSources = rootProject.tasks.findByName("syncSharedSources") ?: rootProject.tasks.register("syncSharedSources") {
    doLast {
        val sharedPaths = listOf(
            "src/main/java/megabytesme/minelights/accessor",
            "src/main/java/megabytesme/minelights/effects",
            "src/main/java/megabytesme/minelights/mixin",
            "src/main/java/megabytesme/minelights/model",
            "src/main/java/megabytesme/minelights/network",
            "src/main/java/megabytesme/minelights/rgb",
            "src/main/java/megabytesme/minelights/runtime",
            "src/main/java/megabytesme/minelights/config/CompassPriority.java",
            "src/main/java/megabytesme/minelights/config/CompassFallbackTarget.java",
            "src/main/java/megabytesme/minelights/config/DimmingMode.java",
            "src/main/java/megabytesme/minelights/config/ExperienceLocatorMode.java",
            "src/main/java/megabytesme/minelights/config/MineLightsConfig.java",
            "src/main/java/megabytesme/minelights/config/SimpleJsonConfig.java",
            "src/main/resources/assets/minelights",
            "src/main/resources/minelights.mixins.json"
        )

        sharedPaths.forEach { relativePath ->
            rootProject.file(relativePath).deleteRecursively()
        }

        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/accessor"))
            into(rootProject.file("src/main/java/megabytesme/minelights/accessor"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/effects"))
            into(rootProject.file("src/main/java/megabytesme/minelights/effects"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/mixin"))
            into(rootProject.file("src/main/java/megabytesme/minelights/mixin"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/model"))
            into(rootProject.file("src/main/java/megabytesme/minelights/model"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/runtime"))
            into(rootProject.file("src/main/java/megabytesme/minelights/runtime"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/SimpleJsonConfig.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/network"))
            into(rootProject.file("src/main/java/megabytesme/minelights/network"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/rgb"))
            into(rootProject.file("src/main/java/megabytesme/minelights/rgb"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/CompassPriority.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/CompassFallbackTarget.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/DimmingMode.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/ExperienceLocatorMode.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/config/MineLightsConfig.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights/config"))
        }
        copy {
            from(rootProject.file("../common/src/main/resources/assets/minelights"))
            into(rootProject.file("src/main/resources/assets/minelights"))
        }
        copy {
            from(rootProject.file("../common/src/main/resources/minelights.mixins.json"))
            into(rootProject.file("src/main/resources"))
        }
    }
}

repositories {
    /**
     * Restricts dependency search of the given [groups] to the [maven URL][url],
     * improving the setup speed.
     */
    fun strictMaven(url: String, alias: String, vararg groups: String) = exclusiveContent {
        forRepository { maven(url) { name = alias } }
        filter { groups.forEach(::includeGroup) }
    }
    strictMaven("https://www.cursemaven.com", "CurseForge", "curse.maven")
    strictMaven("https://api.modrinth.com/maven", "Modrinth", "maven.modrinth")
    strictMaven("https://maven.fabricmc.net/", "FabricMC", "net.fabricmc")
    strictMaven("https://maven.shedaniel.me/", "Shedaniel", "me.shedaniel", "me.shedaniel.cloth")
    strictMaven("https://maven.terraformersmc.com/releases", "TerraformersMC", "com.terraformersmc")
}

dependencies {
    add("minecraft", "com.mojang:minecraft:${stonecutter.current.version}")

    if (!isUnobfuscatedVersion) {
        add("mappings", "net.fabricmc:yarn:${property("deps.yarn")}:v2")
        add("modImplementation", "net.fabricmc:fabric-loader:${property("deps.fabric_loader")}")
        add("modImplementation", "net.fabricmc.fabric-api:fabric-api:${property("deps.fabric_api")}")
        if (usesModrinthModDependencies) {
            add("modCompileOnly", "maven.modrinth:cloth-config:${property("deps.cloth_config")}")
            add("modCompileOnly", "maven.modrinth:modmenu:${property("deps.modmenu")}")
        } else {
            add("modCompileOnly", "curse.maven:${property("deps.cloth_config")}")
            add("modCompileOnly", "curse.maven:${property("deps.modmenu")}")
        }
    } else {
        implementation("net.fabricmc:fabric-loader:${property("deps.fabric_loader")}")
        implementation("net.fabricmc.fabric-api:fabric-api:${property("deps.fabric_api")}")
        if (usesModrinthModDependencies) {
            compileOnly("maven.modrinth:cloth-config:${property("deps.cloth_config")}")
            compileOnly("maven.modrinth:modmenu:${property("deps.modmenu")}")
        } else {
            compileOnly("curse.maven:${property("deps.cloth_config")}")
            compileOnly("curse.maven:${property("deps.modmenu")}")
        }
    }
    // Cloth Config's color fields need me.shedaniel.math.Color, which isn't pulled in transitively.
    compileOnly("me.shedaniel.cloth:basic-math:0.6.1")
}

java {
    withSourcesJar()

    val requiresJava25: Boolean = stonecutter.eval(stonecutter.current.version, ">=26.1")
    val requiresJava21: Boolean = stonecutter.eval(stonecutter.current.version, ">=1.20.6")
    val requiresJava17: Boolean = stonecutter.eval(stonecutter.current.version, ">=1.18")

    val javaVersion: JavaVersion =
        if (requiresJava25) JavaVersion.VERSION_25
        else if (requiresJava21) JavaVersion.VERSION_21
        else if (requiresJava17) JavaVersion.VERSION_17
        else JavaVersion.VERSION_1_8

    if (requiresJava25) {
        toolchain.languageVersion.set(JavaLanguageVersion.of(25))
    }

    targetCompatibility = javaVersion
    sourceCompatibility = javaVersion
}

tasks.withType<JavaCompile>().configureEach {
    if (usesJava8Runtime) {
        options.release.set(8)
    }
}

sourceSets.named("main") {
    java.setSrcDirs(listOf(layout.buildDirectory.dir("generated/stonecutter/main/java")))
    if (!stonecutter.eval(stonecutter.current.version, "<1.19.3")) {
        java.exclude("megabytesme/minelights/mixin/ClientPlayerChatMixin.java")
    }
    if (!stonecutter.eval(stonecutter.current.version, ">=26.4")) {
        java.exclude("megabytesme/minelights/mixin/ClientCommonPacketListenerMixin.java")
    }
}

tasks {
    named("stonecutterPrepare") {
        dependsOn(syncSharedSources)
    }
    named("stonecutterGenerate") {
        dependsOn(syncSharedSources)
    }
    named("compileJava") {
        dependsOn(syncSharedSources)
        dependsOn("stonecutterGenerate")
    }
    named("processResources") {
        dependsOn(syncSharedSources)
    }
    named("sourcesJar") {
        dependsOn(syncSharedSources)
        dependsOn("stonecutterGenerate")
        outputs.upToDateWhen { false }
        (this as Jar).duplicatesStrategy = DuplicatesStrategy.EXCLUDE
        (this as Jar).from(layout.buildDirectory.dir("generated/stonecutter/main/java"))
    }
    matching { it.name == "remapSourcesJar" }.configureEach {
        dependsOn("sourcesJar")
    }

    processResources {
        val needsPlayerChatMixin = stonecutter.eval(stonecutter.current.version, "<1.19.3")
        val needsCommonPacketListenerMixin = stonecutter.eval(stonecutter.current.version, ">=26.4")
        inputs.property("needsPlayerChatMixin", needsPlayerChatMixin)
        inputs.property("needsCommonPacketListenerMixin", needsCommonPacketListenerMixin)
        if (needsPlayerChatMixin) {
            filesMatching("minelights.mixins.json") {
                filter { line: String -> line.replace("\"ClientPlayNetworkHandlerMixin\"", "\"ClientPlayNetworkHandlerMixin\", \"ClientPlayerChatMixin\"") }
            }
        }
        if (needsCommonPacketListenerMixin) {
            filesMatching("minelights.mixins.json") {
                filter { line: String -> line.replace("\"ClientPlayNetworkHandlerMixin\"", "\"ClientPlayNetworkHandlerMixin\", \"ClientCommonPacketListenerMixin\"") }
            }
        }
        inputs.property("id", project.property("mod.id"))
        inputs.property("name", project.property("mod.name"))
        inputs.property("version", project.property("mod.version"))
        inputs.property("minecraft", project.property("mod.mc_dep"))
        inputs.property("description", project.property("mod.description"))
        inputs.property("authors", project.property("mod.authors"))
        inputs.property("license", project.property("mod.license"))
        inputs.property("homepage", project.property("mod.homepage"))
        inputs.property("sources", project.property("mod.sources"))
        inputs.property("issues", project.property("mod.issues"))
        inputs.property("icon", project.property("mod.icon"))
        inputs.property("environment", project.property("mod.environment"))
        inputs.property("modmenu_entrypoint_class", "megabytesme.minelights.config.ModMenuIntegration")
        // Fabric API renamed its root mod from "fabric" to "fabric-api"
        // at the 1.19.3 boundary. Newer 1.19.2 releases provide "fabric".
        val fabricApiId = if (stonecutter.eval(stonecutter.current.version, "<1.19.3")) "fabric" else "fabric-api"
        inputs.property("fabric_api_id", fabricApiId)

        val props = mapOf(
            "id" to project.property("mod.id"),
            "name" to project.property("mod.name"),
            "version" to project.property("mod.version"),
            "minecraft" to project.property("mod.mc_dep"),
            "description" to project.property("mod.description"),
            "authors" to project.property("mod.authors"),
            "license" to project.property("mod.license"),
            "homepage" to project.property("mod.homepage"),
            "sources" to project.property("mod.sources"),
            "issues" to project.property("mod.issues"),
            "icon" to project.property("mod.icon"),
            "environment" to project.property("mod.environment"),
            "modrinth" to project.property("mod.modrinth"),
            "kofi" to project.property("mod.kofi"),
            "discord" to project.property("mod.discord"),
            "modmenu_entrypoint_class" to "megabytesme.minelights.config.ModMenuIntegration",
            "fabric_api_id" to fabricApiId,
            "fabric_loader_constraint" to if (stonecutter.eval(stonecutter.current.version, ">=26.3")) {
                ">=${prop("deps.fabric_loader")}"
            } else "*"
        )

        filesMatching("fabric.mod.json") { expand(props) }
    }
}

val mcVersion = stonecutter.current.version
fun prop(name: String) = project.property(name).toString()

val mainPublishJar = if (isUnobfuscatedVersion) {
    tasks.named<Jar>("jar")
} else {
    tasks.named<Jar>("remapJar")
}

val sourcesPublishJar = if (isUnobfuscatedVersion) {
    tasks.named<Jar>("sourcesJar")
} else {
    tasks.named<Jar>("remapSourcesJar")
}
val modrinthToken = providers.gradleProperty("modrinthToken")
    .orElse(providers.environmentVariable("MODRINTH_TOKEN"))
    .getOrElse("")
val modrinthDryRun = providers.gradleProperty("publish.dryRun")
    .map(String::toBoolean)
    .getOrElse(true)

tasks.register<Copy>("buildAndCollect") {
    group = "build"
    from(mainPublishJar.flatMap { it.archiveFile })
    from(sourcesPublishJar.flatMap { it.archiveFile })
    into(rootProject.layout.buildDirectory.dir("libs/${project.property("mod.version")}"))
    dependsOn(mainPublishJar, sourcesPublishJar)
}

publishMods {
    file = mainPublishJar.flatMap { it.archiveFile }
    additionalFiles.from(sourcesPublishJar.flatMap { it.archiveFile })

    displayName = "${prop("mod.name")} ${prop("mod.version")} for $mcVersion (Fabric)"
    version = "${prop("mod.version")}+${mcVersion}-fabric"
    changelog = rootProject.file("../CHANGELOG.md").readText()
    type = STABLE
    modLoaders.add("fabric")

    dryRun = modrinthDryRun

    modrinth {
        projectId = property("publish.modrinth").toString()
        accessToken = modrinthToken
        val targets = property("mod.mc_targets").toString().split(" ")
        minecraftVersions.addAll(targets)
        // A single MineLights artifact can target several Minecraft releases,
        // but the compile-time Fabric API version may target only one of them.
        // Let Modrinth select the latest Fabric API compatible with the user's
        // Minecraft version rather than installing that exact build everywhere.
        requires("fabric-api")
    }

    /*
    curseforge {
        projectId = property("publish.curseforge").toString()
        accessToken = ""
        minecraftVersions.add(mcVersion)
        requires {
            slug = "fabric-api"
        }
    }
    */
}

publishing {
    repositories {
        maven("...") {
            name = "..."
            credentials(PasswordCredentials::class.java)
            authentication {
                create<BasicAuthentication>("basic")
            }
        }
    }

    publications {
        create<MavenPublication>("mavenJava") {
            groupId = "${prop("mod.group")}.${prop("mod.id")}"
            artifactId = prop("mod.version")
            version = mcVersion

            from(components["java"])
        }
    }
}
