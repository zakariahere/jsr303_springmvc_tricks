package com.elzakaria.validationjsr.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;

import java.util.List;

/**
 * Demonstrates cascading. Note the deliberate contrast:
 *
 *  - shippingAddress is {@code @Valid} → validation RECURSES into its constraints.
 *  - billingAddress is {@code @NotNull} but NOT {@code @Valid} → its inner constraints are SKIPPED,
 *    even with equally bad data. Cascade is opt-in, per reference.
 *  - lines is {@code List<@Valid OrderLineDto>} → the {@code @Valid} on the element type cascades
 *    into each element, yielding indexed paths like {@code lines[0].product}.
 */
public record OrderDto(

        @NotBlank(message = "customer is required")
        String customer,

        @NotNull(message = "shipping address is required")
        @Valid
        AddressDto shippingAddress,

        @NotNull(message = "billing address is required")
        // intentionally NO @Valid — inner address constraints will NOT be checked
        AddressDto billingAddress,

        @NotEmpty(message = "at least one line is required")
        List<@Valid OrderLineDto> lines
) {
}
