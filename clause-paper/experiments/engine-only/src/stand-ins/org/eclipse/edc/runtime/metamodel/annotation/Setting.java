package org.eclipse.edc.runtime.metamodel.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface Setting { String value() default ""; String key() default ""; String description() default ""; String defaultValue() default ""; boolean required() default true; boolean warnOnMissingConfig() default false; String type() default "string"; long min() default 0; long max() default 0; }
