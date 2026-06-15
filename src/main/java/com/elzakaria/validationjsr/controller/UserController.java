package com.elzakaria.validationjsr.controller;

import com.elzakaria.validationjsr.dto.CredentialsDto;
import com.elzakaria.validationjsr.dto.UserDto;
import com.elzakaria.validationjsr.groups.OnCreate;
import com.elzakaria.validationjsr.groups.OnUpdate;
import com.elzakaria.validationjsr.service.UserService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Min;
import jakarta.validation.groups.Default;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * One endpoint per validation mechanism. Note there is NO {@code @Validated} on this class:
 * on Spring 6.1+/Boot 4.x, controller parameter validation is built into the web layer and needs
 * no proxy.
 */
@RestController
@RequestMapping("/users")
public class UserController {

    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    /**
     * PATH 3 — {@code @Valid @RequestBody}. Validated inline by the argument resolver, never proxied.
     * Failure → {@link org.springframework.web.bind.MethodArgumentNotValidException}.
     * Try: POST /users  {"name":"a","email":"nope","age":10}
     */
    @PostMapping
    public UserDto create(@Valid @RequestBody UserDto dto) {
        return dto;
    }

    /**
     * PATH 2 — constraint directly on a controller parameter. Built-in web validation (no proxy).
     * Failure → {@link org.springframework.web.method.annotation.HandlerMethodValidationException}.
     * Try: GET /users?page=0
     */
    @GetMapping
    public String list(@RequestParam @Min(value = 1, message = "page must be >= 1") int page) {
        return "listing page " + page;
    }

    /**
     * PATH 1 — the controller param is NOT constrained here; the {@code @Validated} service proxy
     * does the validating. Failure → {@link jakarta.validation.ConstraintViolationException}.
     * Try: GET /users/promote?age=5
     */
    @GetMapping("/promote")
    public String promote(@RequestParam int age) {
        return userService.promote(age);
    }

    /**
     * Self-invocation trap demo: even age = 5 succeeds, because the service calls its own method
     * via {@code this} and bypasses the proxy. Try: GET /users/promote-self?age=5
     */
    @GetMapping("/promote-self")
    public String promoteSelf(@RequestParam int age) {
        return userService.promoteViaSelfInvocation(age);
    }

    // ----------------------------------------------------------------- validation groups

    /**
     * GROUPS — FOOTGUN. Selecting only {@code OnCreate} means the Default-group constraints
     * (name/email/age) are NOT validated. Only {@code id must be null when creating} can fail here.
     * Try: POST /users/create  {"id":5,"name":"a","email":"nope","age":10}
     *      → ONLY the id error comes back; the bad name/email/age slip through silently.
     */
    @PostMapping("/create")
    public UserDto createGroupOnly(@Validated(OnCreate.class) @RequestBody UserDto dto) {
        return dto;
    }

    /**
     * GROUPS — FIX. Validate {@code Default} AND {@code OnCreate} together so both the id rule and
     * the name/email/age rules run.
     * Try: POST /users/create-fixed  {"id":5,"name":"a","email":"nope","age":10}
     *      → id + name + email + age all reported.
     */
    @PostMapping("/create-fixed")
    public UserDto createFixed(@Validated({Default.class, OnCreate.class}) @RequestBody UserDto dto) {
        return dto;
    }

    /**
     * GROUPS — update path. Here {@code id} is required; Default fields still apply.
     * Try: PUT /users/update  {"name":"Zak","email":"z@example.com","age":30}   (no id)
     *      → "id is required when updating".
     */
    @PutMapping("/update")
    public UserDto update(@Validated({Default.class, OnUpdate.class}) @RequestBody UserDto dto) {
        return dto;
    }

    // ----------------------------------------------------------------- custom constraint

    /**
     * Custom {@code @StrongPassword} constraint. The validator emits one message per failed rule.
     * Try: POST /users/register  {"username":"zak","password":"weak"}
     *      → multiple password errors (too short, no digit, no uppercase, no special).
     * Valid: {"username":"zak","password":"Str0ng!Passw0rd"}  → 200.
     */
    @PostMapping("/register")
    public String register(@Valid @RequestBody CredentialsDto creds) {
        return "registered " + creds.username();
    }
}
