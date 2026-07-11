"use client";

/**
 * 코드 미니 사전 스토어 — 정적 사전(CODE_DICTIONARY) 위에 서버 오버라이드
 * (관리자 편집분, GET /code-dictionary)를 병합해 구독자(PyCode)에게 제공한다.
 * 첫 구독 시 1회 lazy fetch — 실패해도 정적 사전으로 동작(외부 의존 없음).
 */

import { useSyncExternalStore } from "react";
import { getCodeDictOverrides } from "@/lib/api";
import { buildDicts, CODE_DICTIONARY, type Dicts } from "./index";

let overrides: Record<string, unknown> = {};
let dicts: Dicts = CODE_DICTIONARY;
let fetched = false;
const listeners = new Set<() => void>();

function rebuild() {
  dicts = buildDicts(overrides);
  for (const cb of listeners) cb();
}

function ensureFetched() {
  if (fetched || typeof window === "undefined") return;
  fetched = true;
  void getCodeDictOverrides()
    .then((entries) => {
      if (Object.keys(entries).length === 0) return;
      overrides = entries;
      rebuild();
    })
    .catch(() => {});
}

function subscribe(cb: () => void): () => void {
  listeners.add(cb);
  ensureFetched();
  return () => listeners.delete(cb);
}

const getSnapshot = () => dicts;
const getServerSnapshot = () => CODE_DICTIONARY;

/** 저장 성공 후 로컬 즉시 반영(재fetch 불요). */
export function applyDictOverride(dictKey: string, doc: Record<string, unknown>): void {
  overrides = { ...overrides, [dictKey]: doc };
  rebuild();
}

/** 병합된 사전(정적 + 서버 오버라이드) — PyCode 렌더 구독용. */
export function useCodeDicts(): Dicts {
  return useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
}
