package com.elzakaria.validationjsr.advice;

import jakarta.validation.ConstraintViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.HandlerMethodValidationException;

import java.util.List;
import java.util.Map;

/**
 * Surfaces WHICH exception each validation mechanism throws, so the three paths are easy to tell
 * apart from the HTTP response. Each handler reports the exception's simple class name plus the
 * messages.
 *
 * Teaching note: without the {@link ConstraintViolationException} handler below, a violation thrown
 * from the {@code @Validated} service would default to HTTP 500 — Spring does not map it to 400 out
 * of the box (unlike the other two, which are web-aware exceptions).
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    // PATH 3 — @Valid @RequestBody
    @ExceptionHandler(MethodArgumentNotValidException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String, Object> handleRequestBody(MethodArgumentNotValidException ex) {
        List<String> errors = ex.getBindingResult().getFieldErrors().stream()
                .map(fe -> fe.getField() + ": " + fe.getDefaultMessage())
                .toList();
        return body("PATH 3 — @Valid @RequestBody (argument resolver, no proxy)", ex, errors);
    }

    // PATH 2 — constrained controller parameter (built-in web validation)
    @ExceptionHandler(HandlerMethodValidationException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String, Object> handleControllerParam(HandlerMethodValidationException ex) {
        List<String> errors = ex.getAllErrors().stream()
                .map(err -> err.getDefaultMessage())
                .toList();
        return body("PATH 2 — controller param (built-in HandlerMethodValidator, no proxy)", ex, errors);
    }

    // PATH 1 — @Validated service via AOP proxy
    @ExceptionHandler(ConstraintViolationException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String, Object> handleServiceProxy(ConstraintViolationException ex) {
        List<String> errors = ex.getConstraintViolations().stream()
                .map(v -> v.getPropertyPath() + ": " + v.getMessage())
                .toList();
        return body("PATH 1 — @Validated service (MethodValidationInterceptor proxy)", ex, errors);
    }

    private static Map<String, Object> body(String path, Exception ex, List<String> errors) {
        return Map.of(
                "path", path,
                "exception", ex.getClass().getSimpleName(),
                "errors", errors
        );
    }
}
