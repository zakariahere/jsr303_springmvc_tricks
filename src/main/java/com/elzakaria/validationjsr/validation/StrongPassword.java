package com.elzakaria.validationjsr.validation;

import jakarta.validation.Constraint;
import jakarta.validation.Payload;

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * A custom constraint: declares the annotation and wires it to {@link StrongPasswordValidator}.
 *
 * The three members {@code message()}, {@code groups()}, and {@code payload()} are REQUIRED by the
 * Bean Validation spec — omit any and this won't compile as a constraint. The remaining members
 * ({@code minLength}, {@code requireDigit}, ...) are our own configurable knobs, read by the
 * validator's {@code initialize(...)}.
 */
@Documented
@Constraint(validatedBy = StrongPasswordValidator.class)
@Target({ElementType.FIELD, ElementType.PARAMETER, ElementType.ANNOTATION_TYPE})
@Retention(RetentionPolicy.RUNTIME)
public @interface StrongPassword {

    String message() default "password is not strong enough";

    Class<?>[] groups() default {};

    Class<? extends Payload>[] payload() default {};

    int minLength() default 12;

    boolean requireDigit() default true;

    boolean requireUpper() default true;

    boolean requireSpecial() default true;
}
