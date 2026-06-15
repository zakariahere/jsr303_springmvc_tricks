package com.elzakaria.validationjsr.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

/**
 * A nested object with its own constraints. These only run if the REFERENCING field is marked
 * {@code @Valid} (cascade). See {@link OrderDto}: shippingAddress cascades, billingAddress does not.
 */
public record AddressDto(

        @NotBlank(message = "street is required")
        String street,

        @NotBlank(message = "city is required")
        String city,

        @Pattern(regexp = "\\d{4,5}", message = "zip must be 4-5 digits")
        String zipCode
) {
}
