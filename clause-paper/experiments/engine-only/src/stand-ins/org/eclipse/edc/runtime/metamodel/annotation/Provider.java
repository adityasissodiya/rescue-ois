package org.eclipse.edc.runtime.metamodel.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface Provider { boolean isDefault() default false; }
