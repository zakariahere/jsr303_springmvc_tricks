package com.elzakaria.validationjsr.dto;

import com.elzakaria.validationjsr.groups.OnCreate;
import com.elzakaria.validationjsr.groups.OnUpdate;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Null;
import jakarta.validation.constraints.Size;

/**
 * Input model for PATH 3 (@Valid @RequestBody).
 *
 * Constraints are declared on the record components. Hibernate Validator reads them off the
 * generated field/accessor and validates the deserialized object. Note that {@code age} is a
 * boxed {@link Integer} (not {@code int}) so that {@code @NotNull} is meaningful — a primitive
 * could never be null and would silently default to 0.
 *
 * The {@code id} field shows validation GROUPS: it must be null when creating (the server assigns
 * it) and present when updating. These constraints carry a {@code groups} attribute, so they only
 * run when that group is selected via {@code @Validated(group)}. The name/email/age constraints
 * have no {@code groups} attribute, so they belong to the built-in {@code Default} group.
 */
public record UserDto(

        @Null(groups = OnCreate.class, message = "id must be null when creating")
        @NotNull(groups = OnUpdate.class, message = "id is required when updating")
        Long id,

        @NotBlank(message = "name must not be blank")
        @Size(min = 2, max = 50, message = "name must be 2-50 characters")
        String name,

        @NotBlank(message = "email must not be blank")
        @Email(message = "email must be a well-formed address")
        String email,

        @NotNull(message = "age is required")
        @Min(value = 18, message = "age must be at least 18")
        Integer age
) {
}
