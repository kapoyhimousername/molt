package molt.helper;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.List;

/**
 * Calls methods that the SDK does not show. A method is chosen by its name, the number of its arguments and their types.
 * An Integer also fits a long parameter, because Android 13 changed the flags of the package service from int to long.
 */
final class Hidden {
    private Hidden() {
    }

    static Object call(Object target, String name, Object... args) throws Exception {
        return invoke(target, target.getClass(), name, args);
    }

    static Object callStatic(String className, String name, Object... args) throws Exception {
        return invoke(null, Class.forName(className), name, args);
    }

    static Object create(Class<?> type, Object... args) throws Exception {
        for (Constructor<?> c : type.getDeclaredConstructors()) {
            Object[] fitted = fit(c.getParameterTypes(), args);
            if (fitted != null) {
                c.setAccessible(true);
                try {
                    return c.newInstance(fitted);
                } catch (InvocationTargetException e) {
                    throw unwrap(e);
                }
            }
        }
        throw new NoSuchMethodException(type.getName() + " has no constructor with " + args.length + " such arguments");
    }

    static void set(Class<?> type, Object target, String field, Object value) throws Exception {
        Field f = type.getDeclaredField(field);
        f.setAccessible(true);
        f.set(target, value);
    }

    private static Object invoke(Object target, Class<?> type, String name, Object[] args) throws Exception {
        for (Method m : methods(type)) {
            if (!m.getName().equals(name) || (target == null) != Modifier.isStatic(m.getModifiers())) {
                continue;
            }
            Object[] fitted = fit(m.getParameterTypes(), args);
            if (fitted != null) {
                m.setAccessible(true);
                try {
                    return m.invoke(target, fitted);
                } catch (InvocationTargetException e) {
                    throw unwrap(e);
                }
            }
        }
        throw new NoSuchMethodException(type.getName() + "." + name + " with " + args.length + " such arguments");
    }

    private static List<Method> methods(Class<?> type) {
        List<Method> all = new ArrayList<>();
        for (Class<?> c = type; c != null; c = c.getSuperclass()) {
            for (Method m : c.getDeclaredMethods()) {
                all.add(m);
            }
        }
        for (Method m : type.getMethods()) {
            all.add(m);
        }
        return all;
    }

    /** The arguments in the types of the parameters, or null when they do not fit. */
    static Object[] fit(Class<?>[] types, Object[] args) {
        if (types.length != args.length) {
            return null;
        }
        Object[] out = new Object[args.length];
        for (int i = 0; i < args.length; i++) {
            Class<?> t = types[i];
            Object a = args[i];
            if (a == null) {
                if (t.isPrimitive()) {
                    return null;
                }
            } else if (t == long.class && (a instanceof Integer || a instanceof Long)) {
                a = ((Number) a).longValue();
            } else if (t == int.class ? !(a instanceof Integer) : t == boolean.class ? !(a instanceof Boolean) : !t.isInstance(a)) {
                return null;
            }
            out[i] = a;
        }
        return out;
    }

    private static Exception unwrap(InvocationTargetException e) {
        Throwable cause = e.getCause();
        if (cause instanceof Error) {
            throw (Error) cause;
        }
        return cause instanceof Exception ? (Exception) cause : e;
    }
}
