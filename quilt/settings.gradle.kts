pluginManagement {
    repositories {
        mavenCentral()
        gradlePluginPortal()
        maven("https://maven.fabricmc.net/")
        maven("https://maven.quiltmc.org/repository/release")
        maven("https://maven.kikugie.dev/snapshots") { name = "KikuGie Snapshots" }
    }
}

plugins {
    id("dev.kikugie.stonecutter") version "0.7.10"
}

stonecutter {
    create(rootProject) {
        versions(
            "1.14.4", "1.15", "1.16", "1.16.2", "1.17", "1.17.1", "1.18", "1.19", "1.19.3", "1.20", "1.20.5",
            "1.21.2", "1.21.6", "1.21.8", "1.21.9", "1.21.11", "26.1", "26.2", "26.3", "26.4", "26.4.1"
        )
        vcsVersion = "26.3"
    }
}

rootProject.name = "MineLights Quilt"
