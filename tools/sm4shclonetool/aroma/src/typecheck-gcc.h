/* libnotifications' notifications.h (the 2024 releases the plugin is built with) includes "typecheck-gcc.h" in C but
 * does not install it; it only type-checks NotificationModule_SetDefaultValue, which this plugin does not call.
 * This stands in for it (the same pass-through the header uses when the type checker is off). */
#ifndef S4CT_TYPECHECK_GCC_H
#define S4CT_TYPECHECK_GCC_H
#define NotificationModule_SetDefaultValue(type, valueType, param) NotificationModule_SetDefaultValue(type, valueType, param)
#endif
