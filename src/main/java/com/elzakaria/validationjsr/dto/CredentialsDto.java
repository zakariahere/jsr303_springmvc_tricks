package com.elzakaria.validationjsr.dto;

import com.elzakaria.validationjsr.validation.StrongPassword;
import jakarta.validation.constraints.NotBlank;

/**
 * Shows the custom {@link StrongPassword} constraint composed with a built-in one.
 *
 * {@code @NotBlank} owns "present and non-empty"; {@code @StrongPassword} owns "strong enough".
 * Because the validator returns true for null, the two compose cleanly without overlap.
 */
public record CredentialsDto(

        @NotBlank(message = "username must not be blank")
        String username,

        @NotBlank(message = "password must not be blank")
        @StrongPassword(minLength = 12)
        String password
) {
}
