package com.elzakaria.validationjsr.dto;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/**
 * Collection element type. When referenced as {@code List<@Valid OrderLineDto>}, each element is
 * cascaded into, producing indexed violation paths like {@code lines[0].quantity}.
 */
public record OrderLineDto(

        @NotBlank(message = "product is required")
        String product,

        @NotNull(message = "quantity is required")
        @Min(value = 1, message = "quantity must be >= 1")
        Integer quantity
) {
}
