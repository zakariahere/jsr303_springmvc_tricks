package com.elzakaria.validationjsr.groups;

/**
 * Validation group marker for "update" operations. Constraints tagged
 * {@code groups = OnUpdate.class} run only when this group is requested via
 * {@code @Validated(OnUpdate.class)}.
 */
public interface OnUpdate {
}
