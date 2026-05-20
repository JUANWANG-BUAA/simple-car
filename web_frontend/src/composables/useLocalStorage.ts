import { watch, type Ref } from 'vue'

/**
 * Persist one or more refs to localStorage under a shared namespace.
 *
 * Returns ``cached`` – the parsed stored values (or ``defaults`` if missing/corrupt).
 * When any watched ref changes the whole payload is serialised back.
 */
export function useLocalStorage<T extends Record<string, unknown>>(
  storageKey: string,
  refs: Record<keyof T, Ref<T[keyof T]>>,
  defaults: T
): T {
  function load(): T {
    try {
      const raw = localStorage.getItem(storageKey)
      if (raw) {
        return { ...defaults, ...JSON.parse(raw) }
      }
    } catch {
      /* ignore corrupt data */
    }
    return { ...defaults }
  }

  const cached = load()

  // Seed refs with cached values
  for (const key of Object.keys(refs) as (keyof T)[]) {
    const target = refs[key] as Ref
    target.value = cached[key]
  }

  // Persist on change
  watch(
    Object.values(refs) as Ref[],
    () => {
      try {
        const payload: Record<string, unknown> = {}
        for (const key of Object.keys(refs)) {
          payload[key as string] = (refs[key] as Ref).value
        }
        localStorage.setItem(storageKey, JSON.stringify(payload))
      } catch {
        /* quota exceeded or private mode */
      }
    },
    { deep: false }
  )

  return cached
}
