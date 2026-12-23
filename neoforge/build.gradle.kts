import org.gradle.api.file.DuplicatesStrategy
import org.gradle.jvm.tasks.Jar
import net.neoforged.gradle.dsl.common.extensions.subsystems.Subsystems

plugins {
    `java-library`
    id("dev.kikugie.stonecutter")
    id("net.neoforged.gradle.userdev")
    id("me.modmuss50.mod-publish-plugin") version "0.8.+"
}

val modId = property("mod.id").toString()
val modName = property("mod.name").toString()
val modVersion = property("mod.version").toString()
val modGroup = property("mod.group").toString()
val modDescription = property("mod.description").toString()
val modAuthors = property("mod.authors").toString()
val modHomepage = property("mod.homepage").toString()
val modSources = property("mod.sources").toString()
val modIssues = property("mod.issues").toString()
val modLicense = property("mod.license").toString()
val modIcon = property("mod.icon").toString()
val modEnvironment = property("mod.environment").toString()
val mcVersion = stonecutter.current.version
val buildVersion = "$modVersion+$mcVersion-neoforge"
val mcDep = property("mod.mc_dep").toString()
val neoforgeVersion = property("deps.neoforge").toString()

// Binary mode can produce unpatched runtime jars. Minecraft 1.21.11 and later
// may need extra decompiler heap for their large Blocks static initializer.
extensions.configure<Subsystems> {
    decompiler.isDisabled.set(false)
    if (stonecutter.eval(mcVersion, ">=1.21.11")) {
        decompiler.maxMemory.set(providers.gradleProperty("neogradle.subsystems.decompiler.maxMemory").orElse("12g"))
    }
}
val clothConfigVersion = when {
    stonecutter.eval(mcVersion, ">=26.1") -> "26.1.154"
    stonecutter.eval(mcVersion, ">=1.21.11") -> "21.11.153"
    stonecutter.eval(mcVersion, ">=1.21.6") -> "20.0.149"
    stonecutter.eval(mcVersion, ">=1.21.4") -> "19.0.147"
    stonecutter.eval(mcVersion, ">=1.21.2") -> "17.0.144"
    stonecutter.eval(mcVersion, ">=1.21.1") -> "16.0.143"
    stonecutter.eval(mcVersion, ">=1.20.6") -> "15.0.140"
    stonecutter.eval(mcVersion, ">=1.20.5") -> "14.0.139"
    stonecutter.eval(mcVersion, ">=1.20.4") -> "13.0.138"
    else -> "12.0.137"
}
val clothConfigDependency = when {
    stonecutter.eval(mcVersion, ">=26.3") -> "maven.modrinth:cloth-config:${property("deps.cloth_config")}"
    stonecutter.eval(mcVersion, ">=26.1") -> "curse.maven:${property("deps.cloth_config")}"
    else -> "me.shedaniel.cloth:cloth-config-neoforge:$clothConfigVersion"
}

version = buildVersion
group = modGroup
base.archivesName.set(modId)

val syncSharedSources = rootProject.tasks.findByName("syncSharedSources") ?: rootProject.tasks.register("syncSharedSources") {
    doLast {
        val generatedPaths = listOf(
            "src/main/java/megabytesme/minelights/MineLightsClient.java",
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

        generatedPaths.forEach { relativePath ->
            rootProject.file(relativePath).deleteRecursively()
        }

        copy {
            from(rootProject.file("../common/src/main/java/megabytesme/minelights/MineLightsClient.java"))
            into(rootProject.file("src/main/java/megabytesme/minelights"))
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
            from(rootProject.file("overrides/src/main/java/megabytesme/minelights/runtime/PlayerDataCollector.java"))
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
    mavenCentral()
    maven("https://maven.neoforged.net/releases")
    maven("https://maven.parchmentmc.org")
    maven("https://maven.shedaniel.me/")
    maven("https://www.cursemaven.com")
    maven("https://api.modrinth.com/maven")
}

dependencies {
    implementation("net.neoforged:neoforge:$neoforgeVersion")
    compileOnly(clothConfigDependency)
    runtimeOnly(clothConfigDependency)
}

runs {
    configureEach {
        modSource(sourceSets.main.get())
        workingDirectory = project.file("run")
    }
}

java {
    withSourcesJar()

    val javaVersion = when {
        stonecutter.eval(mcVersion, ">=26.1") -> 25
        stonecutter.eval(mcVersion, ">=1.20.5") -> 21
        else -> 17
    }

    // Newer NeoForm source transformers require Java 21 even when targeting older Java 17 mods.
    toolchain.languageVersion.set(JavaLanguageVersion.of(maxOf(javaVersion, 21)))
    targetCompatibility = JavaVersion.toVersion(javaVersion)
    sourceCompatibility = JavaVersion.toVersion(javaVersion)
}

sourceSets.named("main") {
    java.setSrcDirs(listOf(layout.buildDirectory.dir("generated/stonecutter/main/java")))
    java.exclude("megabytesme/minelights/mixin/ClientPlayerChatMixin.java")
    if (!stonecutter.eval(mcVersion, ">=26.4")) {
        java.exclude("megabytesme/minelights/mixin/ClientCommonPacketListenerMixin.java")
    }
    if (stonecutter.eval(mcVersion, ">=26.1")) {
        java.exclude("megabytesme/minelights/config/LiveLogEntry.java")
        java.exclude("megabytesme/minelights/config/LiveStatusEntry.java")
    }
}

tasks.named("stonecutterPrepare") {
    dependsOn(syncSharedSources)
}

tasks.named("stonecutterGenerate") {
    dependsOn(syncSharedSources)
}

tasks.withType<JavaCompile>().configureEach {
    options.encoding = "UTF-8"
    options.release.set(
        when {
            stonecutter.eval(mcVersion, ">=26.1") -> 25
            stonecutter.eval(mcVersion, ">=1.20.5") -> 21
            else -> 17
        }
    )
    dependsOn(syncSharedSources)
    dependsOn("stonecutterPrepare")
    dependsOn("stonecutterGenerate")
}

tasks.processResources {
    val props = mapOf(
        "id" to modId,
        "name" to modName,
        "version" to modVersion,
        "authors" to modAuthors,
        "description" to modDescription,
        "homepage" to modHomepage,
        "sources" to modSources,
        "issues" to modIssues,
        "license" to modLicense,
        "icon" to modIcon,
        "environment" to modEnvironment,
        "minecraft" to mcDep,
        "forge_version" to neoforgeVersion
    )

    props.forEach(inputs::property)
    val needsCommonPacketListenerMixin = stonecutter.eval(mcVersion, ">=26.4")
    inputs.property("needsCommonPacketListenerMixin", needsCommonPacketListenerMixin)
    if (needsCommonPacketListenerMixin) {
        filesMatching("minelights.mixins.json") {
            filter { line: String -> line.replace("\"ClientPlayNetworkHandlerMixin\"", "\"ClientPlayNetworkHandlerMixin\", \"ClientCommonPacketListenerMixin\"") }
        }
    }
    filesMatching(listOf("META-INF/neoforge.mods.toml", "META-INF/mods.toml")) {
        expand(props)
    }

    dependsOn(syncSharedSources)
    dependsOn("stonecutterPrepare")
    dependsOn("stonecutterGenerate")
}

tasks.named<Jar>("jar") {
    dependsOn(syncSharedSources)
    dependsOn("stonecutterPrepare")
    dependsOn("stonecutterGenerate")
    from("src/main/resources") {
        include("META-INF/mods.toml")
    }
}

tasks.named<Jar>("sourcesJar") {
    dependsOn(syncSharedSources)
    dependsOn("stonecutterPrepare")
    dependsOn("stonecutterGenerate")
    duplicatesStrategy = DuplicatesStrategy.EXCLUDE
    from(layout.buildDirectory.dir("generated/stonecutter/main/java"))
    from("src/main/resources") {
        include("META-INF/mods.toml")
    }
}

if (stonecutter.current.isActive) {
    rootProject.tasks.register("buildActive") {
        group = "project"
        dependsOn(tasks.named("build"))
    }
}

val modrinthToken = providers.gradleProperty("modrinthToken")
    .orElse(providers.environmentVariable("MODRINTH_TOKEN"))
    .getOrElse("")
val modrinthDryRun = providers.gradleProperty("publish.dryRun")
    .map(String::toBoolean)
    .getOrElse(true)

publishMods {
    file = tasks.named<Jar>("jar").flatMap { it.archiveFile }
    additionalFiles.from(tasks.named<Jar>("sourcesJar").flatMap { it.archiveFile })

    displayName = "$modName $modVersion for $mcVersion (NeoForge)"
    version = "$modVersion+$mcVersion-neoforge"
    changelog = rootProject.file("../CHANGELOG.md").takeIf { it.exists() }?.readText() ?: "No changelog provided."
    type = STABLE
    modLoaders.add("neoforge")
    
    dryRun = modrinthDryRun

    modrinth {
        projectId = property("publish.modrinth").toString()
        accessToken = modrinthToken
        val targets = property("mod.mc_targets").toString().split(" ")
        minecraftVersions.addAll(targets)
        // The NeoForge settings screen is implemented with Cloth Config.
        // Resolve a version for the player's Minecraft version when installing.
        requires("cloth-config")
    }
}
