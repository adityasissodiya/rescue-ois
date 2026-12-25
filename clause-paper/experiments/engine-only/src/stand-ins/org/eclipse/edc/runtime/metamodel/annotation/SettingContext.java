package org.eclipse.edc.runtime.metamodel.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface SettingContext { String value() default ""; }
