package com.fasterxml.jackson.annotation;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) public @interface JsonAnySetter { boolean enabled() default true; }
