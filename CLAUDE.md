# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A greenfield learning project for **Jakarta Bean Validation** (formerly JSR-380/303) using its
reference implementation, **Hibernate Validator**, inside a Spring Boot MVC app. The goal is to
build fluency with validation so it can be applied confidently in production projects. Expect to
add DTOs, constraint annotations, custom constraints/validators, validation groups, and exception
handling over time — the repo currently ships only a skeleton (bootstrap class + an empty
`UserController`).

## Commands

Use the Maven wrapper (PowerShell on Windows shown first; `./mvnw` works on bash/macOS/Linux):

```powershell
.\mvnw.cmd clean package        # compile, run tests, build the jar
.\mvnw.cmd spring-boot:run      # run the app (default http://localhost:8080)
.\mvnw.cmd test                 # run all tests
.\mvnw.cmd test -D"test=UserControllerTest"            # single test class
.\mvnw.cmd test -D"test=UserControllerTest#rejectsBlankName"   # single test method
```

Note: in PowerShell, quote `-D` args (e.g. `-D"test=..."`) so the shell doesn't mangle them.

## Tech stack (and why it matters)

- **Spring Boot 4.1.0** — uses the *new modular starter names*. This project depends on
  `spring-boot-starter-webmvc` and `spring-boot-starter-validation`, plus the dedicated test
  starters `spring-boot-starter-webmvc-test` and `spring-boot-starter-validation-test`. Do **not**
  reintroduce the legacy `spring-boot-starter-web` / `spring-boot-starter-test` names — they are the
  pre-4.x convention and don't belong here.
- **Java 25** (`<java.version>25</java.version>`).
- **Hibernate Validator** comes in transitively via `spring-boot-starter-validation`. Don't add it
  as a direct dependency; let Boot manage the version.
- **Lombok** is configured as an annotation processor in `maven-compiler-plugin` and excluded from
  the repackaged jar. New model/DTO classes can use `@Data`, `@Getter`, etc.

## How validation works here (the big picture)

Bean Validation in Spring MVC is declarative and trigger-based. The flow that future code should
follow:

1. **Define constraints on a model/DTO** using `jakarta.validation.constraints.*` annotations
   (`@NotNull`, `@NotBlank`, `@Size`, `@Email`, `@Min`, `@Pattern`, …). Hibernate Validator
   provides extra ones under `org.hibernate.validator.constraints.*` (e.g. `@URL`, `@Range`).
2. **Trigger validation at the boundary** in `UserController` (and future controllers):
   - `@Valid` (or `@Validated`) on a `@RequestBody` parameter validates the deserialized object.
     Failures throw **`MethodArgumentNotValidException`**.
   - `@Validated` on the controller *class* plus constraint annotations directly on
     `@RequestParam` / `@PathVariable` method parameters validates those. In Spring 6.1+/Boot 3.2+
     failures surface as **`HandlerMethodValidationException`** (older path: `ConstraintViolationException`).
   - `@Valid` on a nested field cascades validation into the nested object.
3. **Translate violations into HTTP responses** with a `@RestControllerAdvice` /
   `@ExceptionHandler` class — this is where validation errors become clean 400 payloads. (Not yet
   present; add it under a `exception`/`advice` package when error formatting is needed.)

Key distinction worth internalizing while learning: `@Valid` is the Jakarta (Bean Validation) spec
annotation and is what enables *cascading*; `@Validated` is Spring's variant that additionally
supports **validation groups** (e.g. `OnCreate` vs `OnUpdate`). Custom constraints are built by
pairing an `@Constraint`-annotated annotation with a `ConstraintValidator<A, T>` implementation.

## Project layout

- `com.elzakaria.validationjsr.ValidationjsrApplication` — Spring Boot entry point.
- `com.elzakaria.validationjsr.controller` — REST controllers (validation trigger points).
- Suggested homes for new code as the project grows: `model`/`dto` (constrained types),
  `validation`/`constraint` (custom annotations + `ConstraintValidator`s),
  `advice`/`exception` (`@RestControllerAdvice` for violation-to-response mapping).
- `src/main/resources/application.properties` — app config (currently only `spring.application.name`).
- Constraint **messages** can be externalized to `src/main/resources/ValidationMessages.properties`
  (the Bean Validation default bundle) when you move past inline `message = "..."`.
