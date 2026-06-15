package com.elzakaria.validationjsr.validation;

import jakarta.validation.ConstraintValidator;
import jakarta.validation.ConstraintValidatorContext;

import java.util.ArrayList;
import java.util.List;

/**
 * The behavior behind {@link StrongPassword}.
 *
 * Lifecycle: Hibernate Validator instantiates this once, calls {@code initialize(...)} with the
 * annotation instance (so we capture its attributes), then calls {@code isValid(...)} per value.
 *
 * Convention: a {@code null} value is treated as VALID here — null/blank is the job of
 * {@code @NotNull}/{@code @NotBlank}. Mixing "required" into every constraint is a classic smell;
 * keep each constraint single-purpose and compose them.
 */
public class StrongPasswordValidator implements ConstraintValidator<StrongPassword, String> {

    private int minLength;
    private boolean requireDigit;
    private boolean requireUpper;
    private boolean requireSpecial;

    @Override
    public void initialize(StrongPassword ann) {
        this.minLength = ann.minLength();
        this.requireDigit = ann.requireDigit();
        this.requireUpper = ann.requireUpper();
        this.requireSpecial = ann.requireSpecial();
    }

    @Override
    public boolean isValid(String value, ConstraintValidatorContext ctx) {
        if (value == null) {
            return true; // let @NotNull / @NotBlank own nullness
        }

        List<String> problems = new ArrayList<>();
        if (value.length() < minLength) {
            problems.add("must be at least " + minLength + " characters");
        }
        if (requireDigit && value.chars().noneMatch(Character::isDigit)) {
            problems.add("must contain a digit");
        }
        if (requireUpper && value.chars().noneMatch(Character::isUpperCase)) {
            problems.add("must contain an uppercase letter");
        }
        if (requireSpecial && value.chars().allMatch(Character::isLetterOrDigit)) {
            problems.add("must contain a special character");
        }

        if (problems.isEmpty()) {
            return true;
        }

        // Replace the single default message with one violation per failed rule, so the caller
        // learns exactly what to fix instead of a vague "not strong enough".
        ctx.disableDefaultConstraintViolation();
        for (String problem : problems) {
            ctx.buildConstraintViolationWithTemplate(problem).addConstraintViolation();
        }
        return false;
    }
}
