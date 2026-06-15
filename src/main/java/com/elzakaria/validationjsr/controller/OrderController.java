package com.elzakaria.validationjsr.controller;

import com.elzakaria.validationjsr.dto.OrderDto;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * One endpoint to exercise cascading. {@code @Valid} on the body kicks off validation; the cascade
 * then descends into nested objects/collections per the {@code @Valid} markers in {@link OrderDto}.
 */
@RestController
@RequestMapping("/orders")
public class OrderController {

    /**
     * Try (bad nested data in BOTH addresses):
     * POST /orders
     * {"customer":"Zak",
     *  "shippingAddress":{"street":"","city":"","zipCode":"XX"},
     *  "billingAddress":{"street":"","city":"","zipCode":"YY"},
     *  "lines":[{"product":"","quantity":0},{"product":"Book","quantity":2}]}
     *
     * → shippingAddress.* and lines[0].* errors appear; billingAddress.* does NOT (no @Valid).
     */
    @PostMapping
    public String create(@Valid @RequestBody OrderDto order) {
        return "order accepted for " + order.customer();
    }
}
