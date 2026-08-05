"use client";

import {
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
  type KeyboardEvent,
} from "react";
import {
  loadUniversityCatalog,
  normalizeCatalogSearch,
  searchCatalogOptions,
  type UniversityCatalog,
} from "@/lib/university-catalog";

const inputCls =
  "w-full rounded-sm border border-border-input bg-canvas px-3 py-[9px] pr-9 text-[14px] text-ink outline-none transition-colors placeholder:text-faint focus:border-ink disabled:bg-canvas-soft disabled:text-muted";

interface SearchComboboxProps {
  label: string;
  value: string;
  options: string[];
  onChange: (value: string) => void;
  onSelect: (value: string) => void;
  placeholder: string;
  emptyMessage: string;
  loading?: boolean;
  disabled?: boolean;
  describedBy?: string;
}

function SearchCombobox({
  label,
  value,
  options,
  onChange,
  onSelect,
  placeholder,
  emptyMessage,
  loading,
  disabled,
  describedBy,
}: SearchComboboxProps) {
  const baseId = useId();
  const inputId = `${baseId}-input`;
  const listboxId = `${baseId}-listbox`;
  const inputRef = useRef<HTMLInputElement>(null);
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const matches = useMemo(() => searchCatalogOptions(options, value), [options, value]);
  const activeOptionId = activeIndex >= 0 ? `${baseId}-option-${activeIndex}` : undefined;

  useEffect(() => {
    setActiveIndex(matches.length > 0 ? 0 : -1);
  }, [value, options, matches.length]);

  function select(option: string) {
    onSelect(option);
    setOpen(false);
    setActiveIndex(-1);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setOpen(true);
      setActiveIndex((current) => Math.min(current + 1, matches.length - 1));
      return;
    }
    if (event.key === "ArrowUp") {
      event.preventDefault();
      setOpen(true);
      setActiveIndex((current) => Math.max(current - 1, 0));
      return;
    }
    if (event.key === "Enter" && open && activeIndex >= 0 && matches[activeIndex]) {
      event.preventDefault();
      select(matches[activeIndex]);
      return;
    }
    if (event.key === "Escape") {
      setOpen(false);
      setActiveIndex(-1);
    }
  }

  const showPanel = open && !disabled && (loading || value.trim().length > 0);

  return (
    <div className="relative flex flex-col gap-1.5">
      <label htmlFor={inputId} className="text-[14px] font-semibold text-ink">
        {label}
      </label>
      <span className="relative block">
        <input
          id={inputId}
          ref={inputRef}
          type="text"
          required
          maxLength={160}
          autoComplete="off"
          role="combobox"
          aria-autocomplete="list"
          aria-expanded={showPanel}
          aria-controls={listboxId}
          aria-activedescendant={activeOptionId}
          aria-describedby={describedBy}
          value={value}
          onChange={(event) => {
            onChange(event.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onBlur={() => {
            window.setTimeout(() => setOpen(false), 100);
          }}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled}
          className={inputCls}
        />
        <span
          aria-hidden="true"
          className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-[15px] font-normal text-muted"
        >
          ⌕
        </span>
      </span>

      {showPanel && (
        <div
          id={listboxId}
          role="listbox"
          className="absolute left-0 right-0 top-[68px] z-30 max-h-64 overflow-y-auto rounded-md border border-hairline bg-canvas py-1 shadow-float"
        >
          {loading ? (
            <p className="m-0 px-3 py-2.5 text-[13px] font-normal text-muted" aria-live="polite">
              목록을 불러오는 중입니다…
            </p>
          ) : matches.length > 0 ? (
            matches.map((option, index) => (
              <button
                key={option}
                id={`${baseId}-option-${index}`}
                type="button"
                role="option"
                aria-selected={index === activeIndex}
                onMouseDown={(event) => event.preventDefault()}
                onMouseEnter={() => setActiveIndex(index)}
                onClick={() => select(option)}
                className={`block w-full px-3 py-2 text-left text-[13px] font-normal transition-colors ${
                  index === activeIndex ? "bg-canvas-soft text-ink" : "bg-canvas text-secondary"
                }`}
              >
                {option}
              </button>
            ))
          ) : (
            <p className="m-0 px-3 py-2.5 text-[13px] font-normal leading-[1.5] text-muted">
              {emptyMessage}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

interface UniversityMajorComboboxProps {
  university: string;
  major: string;
  onUniversityChange: (value: string) => void;
  onMajorChange: (value: string) => void;
  disabled?: boolean;
}

export function UniversityMajorCombobox({
  university,
  major,
  onUniversityChange,
  onMajorChange,
  disabled,
}: UniversityMajorComboboxProps) {
  const hintId = useId();
  const [catalog, setCatalog] = useState<UniversityCatalog | null>(null);
  const [catalogError, setCatalogError] = useState(false);

  useEffect(() => {
    let cancelled = false;
    loadUniversityCatalog().then(
      (loaded) => {
        if (!cancelled) setCatalog(loaded);
      },
      () => {
        if (!cancelled) setCatalogError(true);
      },
    );
    return () => {
      cancelled = true;
    };
  }, []);

  const universityNames = useMemo(
    () => catalog?.universities.map((item) => item.name) ?? [],
    [catalog],
  );
  const selectedUniversity = useMemo(() => {
    const normalizedValue = normalizeCatalogSearch(university);
    return catalog?.universities.find(
      (item) => normalizeCatalogSearch(item.name) === normalizedValue,
    );
  }, [catalog, university]);

  function changeUniversity(value: string) {
    onUniversityChange(value);
    if (major) onMajorChange("");
  }

  return (
    <>
      <SearchCombobox
        label="대학"
        value={university}
        options={universityNames}
        onChange={changeUniversity}
        onSelect={changeUniversity}
        placeholder="대학명을 입력해주세요."
        emptyMessage="일치하는 대학이 없습니다. 목록에 없다면 그대로 직접 입력할 수 있습니다."
        loading={!catalog && !catalogError}
        disabled={disabled}
        describedBy={hintId}
      />
      <p id={hintId} className="-mt-2 mb-0 text-[12px] font-normal leading-[1.5] text-muted">
        한 글자씩 입력하면 국내 대학 목록이 좁혀집니다.
      </p>

      <SearchCombobox
        label="학과"
        value={major}
        options={selectedUniversity?.majors ?? []}
        onChange={onMajorChange}
        onSelect={onMajorChange}
        placeholder={selectedUniversity ? "학과명을 입력해 검색" : "대학을 먼저 선택하거나 직접 입력"}
        emptyMessage={
          selectedUniversity
            ? "일치하는 학과가 없습니다. 최신 신설·개편 학과는 그대로 직접 입력할 수 있습니다."
            : "대학 목록에서 학교를 선택하면 해당 대학의 학과가 표시됩니다."
        }
        loading={!catalog && !catalogError}
        disabled={disabled}
      />

      {catalog && (
        <p className="-mt-2 mb-0 text-[11px] font-normal leading-[1.5] text-muted">
          대학알리미 {catalog.meta.year}년 자료 기준 · {catalog.meta.university_count.toLocaleString("ko-KR")}개 대학
        </p>
      )}
      {catalogError && (
        <p className="-mt-2 mb-0 text-[12px] font-normal leading-[1.5] text-err" role="status">
          목록을 불러오지 못했습니다. 대학과 학과를 직접 입력해주세요.
        </p>
      )}
    </>
  );
}
