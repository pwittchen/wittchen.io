---
title: "jrs beats the Gradle daemon"
date: 2026-12-09T12:00:00+01:00
tags:
- java
- jvm
- rust
- gradle
- maven
- performance
- open-source
---

{{< rawhtml >}}
<img src="/posts/2026/jrs-benchmarks/jrs_beats_gradle_daemon.png" alt="jrs beats the Gradle daemon: benchmark results of jrs" style="border: none;">
{{< /rawhtml >}}

A few months ago I wrote about [jrs](/notes/jrs/), a build system for the JVM written in Rust. Since then it got a [benchmarks page](https://getjrs.dev/benchmarks/), where jrs is compared with Maven and Gradle on the same projects. The short version: in the builds you run most often, jrs is faster than a warm Gradle daemon.

That's not obvious. The Gradle daemon exists exactly to make builds fast: it keeps a warm JVM, the loaded build model and the JIT-compiled code around between builds, so the next build doesn't pay for start-up. jrs does the opposite. It's one native binary that starts in milliseconds and keeps nothing running between builds. It turns out that when there's nothing to warm up, there's nothing to wait for either.

## The numbers

These are the results for jrs 0.16.0. Each scenario was built the same way by every tool, on the same machine:

| Scenario | jrs | Gradle daemon | Maven |
|---|---|---|---|
| No-op build | 61 ms | 346 ms | 1.06 s |
| Run, to first output | 126 ms | 395 ms | 992 ms |
| Spring Boot fat jar | 155 ms | 504 ms | 1.98 s |
| Edit, 2000 classes | 347 ms | 589 ms | 5.16 s |
| API change, 2000 classes | 333 ms | 658 ms | 2.84 s |
| Cold build, Spring Boot | 1.00 s | 16.4 s | 3.05 s |

Across all five benchmark projects it looks like this:

- **No-op builds** take 61-81 ms, which is 4.0-7.3× faster than a warm Gradle daemon, 14-20× faster than Maven and 28-38× faster than Gradle without a daemon.
- **One-file edits** take 207-347 ms, 1.6-1.8× ahead of a warm daemon.
- **API changes** take 192-333 ms, 1.6-2.0× ahead of a warm daemon. When a public method is added, jrs recompiles the class, its subclasses and only those sources that use the new method's name, not every user of the class.
- **Fat jars** are 6.1-8.6× faster than `shadowJar` on a warm daemon, and the Spring Boot jar takes 155 ms against 504 ms for `bootJar`.
- **Cold builds** with empty caches take 1.0-1.7 s, against 13-18 s for Gradle, which sets up its whole home first, and 1.9-3.5 s for Maven.
- **On CI**, where there's no warm daemon, jrs is faster than Gradle and Maven in every scenario.

Most builds in a working day change nothing or one file. That's where start-up dominates, and that's exactly where jrs wins the most.

## Where Gradle is still faster

Not everywhere. A warm daemon pays off when there's a lot of compiling to do, because it has a warm `javac` already loaded:

| Scenario | jrs | Gradle daemon |
|---|---|---|
| Tests after an edit, 2000 classes | 1.19 s | 1.06 s |
| Clean build, 6 modules | 715 ms | 686 ms (configuration cache) |
| Clean build, 2000 classes | 1.55 s | 1.46 s |

The gaps are 29 to 130 ms, under a fifth of a second in every case, and all of them are on the two largest projects, against a daemon that was already warm from earlier builds. In the same scenarios Gradle without a daemon took 2.7-4.3× as long as jrs. I think it's important to show these losses too. A benchmark page that shows only wins is marketing, not a benchmark.

## How it was measured

I tried to make the comparison fair:

- **The same build, three times.** Each project has a `jrs.toml`, a `pom.xml` and a `build.gradle.kts` for the same sources, dependencies, `--release` level, JUnit 5 tests and fat jar.
- **Checked before timed.** No project is timed until every tool resolves the same runtime classpath, runs the same tests with no failures, prints the same output and builds a jar that starts.
- **No network, no build cache.** All tools read from one local mirror of Maven Central and the Gradle Plugin Portal, with their build caches off.
- **Default configuration.** No tuning flags that jrs has no counterpart for. Runs go round-robin over the tools.
- **Gradle measured three ways:** with a warm daemon, with the configuration cache and with `--no-daemon`, which is what a CI job or the first command of the day sees.

The setup was jrs 0.16.0, Maven 3.10.0 and Gradle 9.1.0 on Amazon Corretto 25.0.2, on a MacBook Pro with the M4 Max chip. One caveat: every number comes from a single run with no warm-up. The harness supports seven measured runs and two warm-ups per scenario, and these numbers will be replaced with them once they're published. Individual cells can move by tens of milliseconds, but the pattern held across all five projects and all twelve benchmark passes, from jrs 0.11.0 to 0.16.0.

You can run the benchmarks on your own machine:

```
git clone https://github.com/pwittchen/jrs && cd jrs
JRS_BENCH_RECORD=1 cargo bench --bench compare   # fill the local mirror, once
cargo bench --bench compare                      # writes benchmarks/REPORT.md
```

## Try it on your project

`jrs migrate` writes a `jrs.toml` next to your `pom.xml` or Gradle build and leaves the original untouched, so the comparison costs one command:

```
cd my-project
jrs migrate
time jrs build   # then once more, with nothing changed
```

jrs is still experimental and it's not a replacement for Maven or Gradle: it does a deliberately narrow subset of what they do. But if you have a Java service or a library that fits in that subset, it's worth a try.

## Links

- benchmarks: [getjrs.dev/benchmarks](https://getjrs.dev/benchmarks/)
- website and docs: [getjrs.dev](https://getjrs.dev)
- source code: [github.com/pwittchen/jrs](https://github.com/pwittchen/jrs)
- all benchmark passes: [specs/BENCHMARKS_SUMMARY.md](https://github.com/pwittchen/jrs/blob/master/specs/BENCHMARKS_SUMMARY.md)
