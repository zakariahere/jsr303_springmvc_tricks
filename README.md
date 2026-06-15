# Jakarta Bean Validation — Spring MVC Tricks & Traps

> A hands-on lab for **Jakarta Bean Validation** (formerly JSR-380 / JSR-303) and its reference
> implementation, **Hibernate Validator**, running inside a **Spring Boot MVC** app.

Most validation tutorials show you the happy path: slap `@NotBlank` on a field, add `@Valid`, get a
400. This project goes the other way. Every endpoint here exists to expose a **distinct mechanism, a
distinct exception, or a deliberate footgun** — the things that bite people in real projects. The
code is heavily commented so each file doubles as a lesson.

---

## Why this exists

Spring wires Bean Validation into *three* different places, and they behave differently in ways that
aren't obvious until something silently fails to validate. The goal here is to internalize:

- **Which trigger** runs validation (request body vs. controller param vs. service method).
- **Which exception** each one throws — and why one of them defaults to HTTP 500 instead of 400.
- **When cascade happens** (`@Valid`) vs. when it's silently skipped.
- **How validation groups** can quietly disable the constraints you thought were running.
- **How to build a custom constraint** that reports one clear message per broken rule.

---

## Tech stack

| Thing | Version / note |
|-------|----------------|
| **Spring Boot** | `4.1.0` — uses the **new modular starters** (`spring-boot-starter-webmvc`, `spring-boot-starter-validation`). The legacy `spring-boot-starter-web` / `spring-boot-starter-test` names are intentionally **not** used. |
| **Java** | `25` |
| **Hibernate Validator** | Pulled in **transitively** by `spring-boot-starter-validation` — version managed by Boot, never declared directly. |
| **Lombok** | Configured as an annotation processor and excluded from the repackaged jar. |
| **DTOs** | Java `record`s — constraints sit on record components. |
| **HTTP port** | `8877` (see `application.properties`). |

---

## Quick start

Use the Maven wrapper. PowerShell (Windows) shown first; `./mvnw` works on bash/macOS/Linux.

```powershell
.\mvnw.cmd spring-boot:run      # run the app  →  http://localhost:8877
.\mvnw.cmd clean package        # compile, test, build the jar
.\mvnw.cmd test                 # run all tests
```

> In PowerShell, quote `-D` args so the shell doesn't mangle them, e.g.
> `.\mvnw.cmd test -D"test=ValidationjsrApplicationTests"`.

---

## The big idea: three validation paths, three exceptions

This is the heart of the project. The same `@Min`/`@NotBlank` constraint surfaces through **three
different machines**, and each throws something different. The
[`GlobalExceptionHandler`](src/main/java/com/elzakaria/validationjsr/advice/GlobalExceptionHandler.java)
maps all three to a clean 400 and labels which path produced it.

| # | Trigger | Wiring | Exception thrown | Mapped by |
|---|---------|--------|------------------|-----------|
| **1** | Constraint on a **service method** param, class annotated `@Validated` | AOP/CGLIB proxy (`MethodValidationInterceptor`) | `ConstraintViolationException` | **You must** — defaults to **500** otherwise! |
| **2** | Constraint **directly on a controller** param (`@RequestParam`/`@PathVariable`) | Built-in `HandlerMethodValidator` (Spring 6.1+/Boot 3.2+, **no proxy**) | `HandlerMethodValidationException` | Spring (web-aware → 400) |
| **3** | `@Valid` on a **`@RequestBody`** | `RequestResponseBodyMethodProcessor` argument resolver (no proxy) | `MethodArgumentNotValidException` | Spring (web-aware → 400) |

**The trap in path 1:** a `ConstraintViolationException` from a `@Validated` service is *not*
web-aware, so without the explicit `@ExceptionHandler` it becomes a **500**, not a 400. Paths 2 and 3
throw web-aware exceptions that Spring already maps for you.

---

## Endpoint cheat sheet

Once the app is running on `:8877`, here's the guided tour. (Examples use `curl`; any HTTP client
works.)

### Path 3 — `@Valid @RequestBody`
```bash
curl -X POST localhost:8877/users -H "Content-Type: application/json" \
  -d '{"name":"a","email":"nope","age":10}'
# → 400, MethodArgumentNotValidException: name/email/age all reported
```

### Path 2 — constrained controller parameter
```bash
curl "localhost:8877/users?page=0"
# → 400, HandlerMethodValidationException: "page must be >= 1"
```

### Path 1 — `@Validated` service via proxy
```bash
curl "localhost:8877/users/promote?age=5"
# → 400, ConstraintViolationException: "service: age must be >= 18"
```

### 🪤 Self-invocation trap (proxy bypass)
```bash
curl "localhost:8877/users/promote-self?age=5"
# → 200 (!). The service calls its own method via `this`, bypassing the proxy,
#   so validation never runs. Classic Spring AOP gotcha.
```

### 🪤 Validation groups footgun
```bash
curl -X POST localhost:8877/users/create -H "Content-Type: application/json" \
  -d '{"id":5,"name":"a","email":"nope","age":10}'
# → ONLY the `id` error comes back. Selecting @Validated(OnCreate.class) drops the
#   Default group, so the bad name/email/age slip through SILENTLY.
```

### ✅ Groups footgun — fixed
```bash
curl -X POST localhost:8877/users/create-fixed -H "Content-Type: application/json" \
  -d '{"id":5,"name":"a","email":"nope","age":10}'
# → id + name + email + age all reported. @Validated({Default.class, OnCreate.class})
#   runs BOTH groups.
```

### Groups — update path
```bash
curl -X PUT localhost:8877/users/update -H "Content-Type: application/json" \
  -d '{"name":"Zak","email":"z@example.com","age":30}'
# → "id is required when updating" (OnUpdate flips the id rule from @Null to @NotNull)
```

### Custom constraint — `@StrongPassword`
```bash
curl -X POST localhost:8877/users/register -H "Content-Type: application/json" \
  -d '{"username":"zak","password":"weak"}'
# → multiple messages: too short, no digit, no uppercase, no special char.

curl -X POST localhost:8877/users/register -H "Content-Type: application/json" \
  -d '{"username":"zak","password":"Str0ng!Passw0rd"}'   # → 200
```

### Cascading — `@Valid` recurses (and where it doesn't)
```bash
curl -X POST localhost:8877/orders -H "Content-Type: application/json" -d '{
  "customer":"Zak",
  "shippingAddress":{"street":"","city":"","zipCode":"XX"},
  "billingAddress":{"street":"","city":"","zipCode":"YY"},
  "lines":[{"product":"","quantity":0},{"product":"Book","quantity":2}]
}'
# → shippingAddress.* and lines[0].* errors appear.
#   billingAddress.* does NOT — it's @NotNull but NOT @Valid, so cascade is skipped.
```

---

## Footguns demonstrated (the part that makes this worth reading)

| Trap | Where | What surprises people |
|------|-------|-----------------------|
| **500 instead of 400** | `GlobalExceptionHandler` | A `@Validated` service throws a non-web exception; Spring won't map it to 400 for you. |
| **Self-invocation bypass** | `UserService.promoteViaSelfInvocation` | Calling a proxied method via `this` skips the proxy → **no validation**. |
| **Groups drop Default** | `UserController.createGroupOnly` | `@Validated(OnCreate.class)` runs *only* that group; the `Default` constraints (name/email/age) stop running. |
| **Cascade is opt-in** | `OrderDto.billingAddress` | `@NotNull` without `@Valid` validates the reference but **not** the object's inner constraints. |
| **Primitive vs. boxed** | `UserDto.age` | `age` is `Integer`, not `int`, so `@NotNull` is meaningful — a primitive defaults to `0` and can never be null. |

---

## How a custom constraint is built

Two pieces, always paired:

1. **The annotation** —
   [`@StrongPassword`](src/main/java/com/elzakaria/validationjsr/validation/StrongPassword.java).
   Must declare `message()`, `groups()`, and `payload()` (spec-required), plus any configurable
   knobs (`minLength`, `requireDigit`, …). `@Constraint(validatedBy = ...)` links it to its logic.
2. **The validator** —
   [`StrongPasswordValidator`](src/main/java/com/elzakaria/validationjsr/validation/StrongPasswordValidator.java)
   implements `ConstraintValidator<StrongPassword, String>`. `initialize(...)` captures the
   annotation's attributes; `isValid(...)` runs per value.

Two conventions worth copying:

- **`null` is treated as valid.** Nullness is the job of `@NotNull` / `@NotBlank`. Keeping each
  constraint single-purpose lets them compose cleanly (see `CredentialsDto`).
- **One violation per broken rule.** The validator calls `disableDefaultConstraintViolation()` and
  builds a fresh message per problem, so the caller learns *exactly* what to fix instead of a vague
  "not strong enough".

---

## `@Valid` vs. `@Validated` — the one-line mental model

| | `@Valid` | `@Validated` |
|--|----------|--------------|
| Source | Jakarta Bean Validation spec | Spring |
| Enables **cascading** | ✅ | ❌ |
| Enables **validation groups** | ❌ | ✅ |
| Typical home | `@RequestBody`, nested fields | controller class / service class, with a group argument |

---

## Project layout

```
src/main/java/com/elzakaria/validationjsr/
├── ValidationjsrApplication.java      # Spring Boot entry point
├── controller/
│   ├── UserController.java            # paths 1–3, groups, custom constraint, self-invocation trap
│   └── OrderController.java           # cascading (@Valid recursion)
├── service/
│   └── UserService.java               # PATH 1 — @Validated proxy + self-invocation trap
├── dto/
│   ├── UserDto.java                   # @NotBlank/@Email/@Min/@Size + groups on `id`
│   ├── CredentialsDto.java            # composes @NotBlank with custom @StrongPassword
│   ├── OrderDto.java                  # cascade: shipping cascades, billing does NOT
│   ├── OrderLineDto.java              # List<@Valid OrderLineDto> element constraints
│   └── AddressDto.java                # nested constraints, only run when cascaded into
├── groups/
│   ├── OnCreate.java                  # group marker (empty interface)
│   └── OnUpdate.java
├── validation/
│   ├── StrongPassword.java            # custom @Constraint annotation
│   └── StrongPasswordValidator.java   # ConstraintValidator implementation
└── advice/
    └── GlobalExceptionHandler.java    # maps all three exceptions → labeled 400
```

---

## Suggested learning route

1. Read `UserController` top to bottom — it's narrated path by path.
2. Hit each endpoint with the cheat sheet above and watch the `path` / `exception` fields in the
   response change.
3. Open `GlobalExceptionHandler` and connect each handler to the path that triggered it.
4. Trip the footguns on purpose (groups, self-invocation, billing cascade) and confirm what *doesn't*
   get reported.
5. Read the custom-constraint pair and try changing `@StrongPassword(minLength = 12)`.

---

## Status

A greenfield learning project — there's no persistence, no security, and DTOs simply echo back. The
value is in the validation wiring and the comments, not in being a product. Expect it to keep
growing as more corners of the spec get explored.
