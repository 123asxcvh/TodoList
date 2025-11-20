import { useState, useEffect, useCallback } from 'react';

interface ApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  lastUpdated: number | null;
}

interface UseApiStateOptions<T> {
  initialData?: T;
  onSuccess?: (data: T) => void;
  onError?: (error: string) => void;
  autoReset?: boolean;
  resetDelay?: number;
}

export function useApiState<T = any>(
  options: UseApiStateOptions<T> = {}
): [ApiState<T>, (data: T) => void, (error: string) => void, () => void] {
  const [state, setState] = useState<ApiState<T>>({
    data: options.initialData || null,
    loading: false,
    error: null,
    lastUpdated: null,
  });

  const setLoading = useCallback((loading: boolean) => {
    setState(prev => ({ ...prev, loading }));
  }, []);

  const setData = useCallback((data: T) => {
    setState(prev => ({
      ...prev,
      data,
      loading: false,
      error: null,
      lastUpdated: Date.now(),
    }));
    options.onSuccess?.(data);
  }, [options.onSuccess]);

  const setError = useCallback((error: string) => {
    setState(prev => ({
      ...prev,
      data: null,
      loading: false,
      error,
      lastUpdated: Date.now(),
    }));
    options.onError?.(error);

    // 自动重置错误状态
    if (options.autoReset && options.resetDelay) {
      setTimeout(() => {
        setState(prev => ({ ...prev, error: null }));
      }, options.resetDelay);
    }
  }, [options.onError, options.autoReset, options.resetDelay]);

  const reset = useCallback(() => {
    setState({
      data: options.initialData || null,
      loading: false,
      error: null,
      lastUpdated: null,
    });
  }, [options.initialData]);

  return [state, setData, setError, setLoading];
}

// 异步操作hook
export function useAsyncOperation<T = any>(
  operation: () => Promise<T>,
  dependencies: any[] = [],
  options: UseApiStateOptions<T> = {}
) {
  const [state, setData, setError, setLoading] = useApiState<T>(options);

  const execute = useCallback(async () => {
    setLoading(true);
    try {
      const result = await operation();
      setData(result);
      return result;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      setError(errorMessage);
      throw error;
    }
  }, [operation, setData, setError, setLoading]);

  useEffect(() => {
    if (dependencies.length > 0) {
      execute();
    }
  }, dependencies);

  return {
    ...state,
    execute,
    refresh: execute,
  };
}

// 防抖hook
export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}

// 本地存储hook
export function useLocalStorage<T>(
  key: string,
  initialValue: T
): [T, (value: T | ((val: T) => T)) => void, () => void] {
  const [storedValue, setStoredValue] = useState<T>(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.error(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  const setValue = useCallback((value: T | ((val: T) => T)) => {
    try {
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.error(`Error setting localStorage key "${key}":`, error);
    }
  }, [key, storedValue]);

  const removeValue = useCallback(() => {
    try {
      window.localStorage.removeItem(key);
      setStoredValue(initialValue);
    } catch (error) {
      console.error(`Error removing localStorage key "${key}":`, error);
    }
  }, [key, initialValue]);

  return [storedValue, setValue, removeValue];
}

// API调用状态管理hook
export function useApiCall<T = any>(
  apiCall: () => Promise<T>,
  immediate: boolean = false,
  options: UseApiStateOptions<T> = {}
) {
  const [state, setData, setError, setLoading] = useApiState<T>(options);
  const [isCalled, setIsCalled] = useState(false);

  const execute = useCallback(async () => {
    setLoading(true);
    try {
      const result = await apiCall();
      setData(result);
      setIsCalled(true);
      return result;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      setError(errorMessage);
      throw error;
    }
  }, [apiCall, setData, setError, setLoading]);

  useEffect(() => {
    if (immediate && !isCalled) {
      execute();
    }
  }, [immediate, isCalled, execute]);

  return {
    ...state,
    execute,
    reset: () => {
      setData(options.initialData || null as T);
      setIsCalled(false);
    },
  };
}

// 表单状态管理hook
export function useFormState<T extends Record<string, any>>(
  initialValues: T,
  validation?: (values: T) => Partial<Record<keyof T, string>>
) {
  const [values, setValues] = useState<T>(initialValues);
  const [errors, setErrors] = useState<Partial<Record<keyof T, string>>>({});
  const [touched, setTouched] = useState<Partial<Record<keyof T, boolean>>>({});

  const setValue = useCallback((field: keyof T, value: any) => {
    setValues(prev => ({ ...prev, [field]: value }));
    setTouched(prev => ({ ...prev, [field]: true }));

    // 实时验证
    if (validation) {
      const validationErrors = validation({ ...values, [field]: value });
      setErrors(prev => ({ ...prev, [field]: validationErrors[field] || '' }));
    }
  }, [values, validation]);

  const setValuesBulk = useCallback((newValues: Partial<T>) => {
    setValues(prev => ({ ...prev, ...newValues }));
  }, []);

  const setError = useCallback((field: keyof T, error: string) => {
    setErrors(prev => ({ ...prev, [field]: error }));
  }, []);

  const validate = useCallback(() => {
    if (validation) {
      const validationErrors = validation(values);
      setErrors(validationErrors);
      return Object.keys(validationErrors).length === 0;
    }
    return true;
  }, [values, validation]);

  const reset = useCallback(() => {
    setValues(initialValues);
    setErrors({});
    setTouched({});
  }, [initialValues]);

  const isDirty = Object.keys(touched).some(key => values[key as keyof T] !== initialValues[key as keyof T]);
  const isValid = Object.keys(errors).every(key => !errors[key as keyof T]);

  return {
    values,
    errors,
    touched,
    setValue,
    setValuesBulk,
    setError,
    validate,
    reset,
    isDirty,
    isValid,
  };
}