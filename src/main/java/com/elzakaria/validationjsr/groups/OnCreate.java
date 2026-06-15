package com.elzakaria.validationjsr.groups;

/**
 * Validation group marker for "create" operations. A group is just a type token — an empty
 * interface. Constraints tagged {@code groups = OnCreate.class} run only when this group is
 * requested via {@code @Validated(OnCreate.class)}.
 */
public interface OnCreate {
}
