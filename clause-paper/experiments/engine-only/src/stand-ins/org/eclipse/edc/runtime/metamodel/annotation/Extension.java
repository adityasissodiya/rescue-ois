package org.eclipse.edc.runtime.metamodel.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface Extension { String value() default ""; String[] categories() default {}; }
