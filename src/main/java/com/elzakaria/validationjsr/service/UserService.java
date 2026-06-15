package com.elzakaria.validationjsr.service;

import jakarta.validation.constraints.Min;
import org.springframework.stereotype.Service;
import org.springframework.validation.annotation.Validated;

/**
 * PATH 1 — method validation via AOP proxy.
 *
 * The class-level {@code @Validated} is what makes {@link org.springframework.validation.beanvalidation.MethodValidationPostProcessor}
 * wrap this bean in a CGLIB proxy at startup. At call time the {@code MethodValidationInterceptor}
 * validates the parameters BEFORE the method body runs. A failure throws
 * {@link jakarta.validation.ConstraintViolationException}.
 *
 * Remove {@code @Validated} and the {@code @Min} below is silently ignored — the proxy is keyed
 * off the class annotation, not the parameter constraints.
 */
@Service
@Validated
public class UserService {

    /** Validated through the proxy. Call with age &lt; 18 to trigger ConstraintViolationException. */
    public String promote(@Min(value = 18, message = "service: age must be >= 18") int age) {
        return "promoted user aged " + age;
    }

    /**
     * Self-invocation trap: calling {@link #promote(int)} via {@code this} goes straight to the
     * target object, bypassing the proxy — so NO validation happens here. Even age = 5 succeeds.
     */
    public String promoteViaSelfInvocation(int age) {
        return this.promote(age);
    }
}
