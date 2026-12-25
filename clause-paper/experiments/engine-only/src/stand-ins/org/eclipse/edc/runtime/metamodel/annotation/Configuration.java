package org.eclipse.edc.runtime.metamodel.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface Configuration { String context() default ""; }
