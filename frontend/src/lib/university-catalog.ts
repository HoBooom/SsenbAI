export interface UniversityCatalogEntry {
  name: string;
  majors: string[];
}

export interface UniversityCatalog {
  meta: {
    source_name: string;
    source_url: string;
    provider: string;
    year: string;
    data_as_of: string;
    university_count: number;
    major_count: number;
  };
  universities: UniversityCatalogEntry[];
}

let catalogPromise: Promise<UniversityCatalog> | null = null;

export function normalizeCatalogSearch(value: string): string {
  return value.normalize("NFKC").toLocaleLowerCase("ko-KR").replace(/\s+/g, "");
}

export function searchCatalogOptions(options: string[], query: string, limit = 8): string[] {
  const normalizedQuery = normalizeCatalogSearch(query);
  if (!normalizedQuery) return options.slice(0, limit);

  return options
    .map((option, index) => {
      const normalizedOption = normalizeCatalogSearch(option);
      const matchIndex = normalizedOption.indexOf(normalizedQuery);
      return { option, index, matchIndex };
    })
    .filter((result) => result.matchIndex >= 0)
    .sort((a, b) => a.matchIndex - b.matchIndex || a.index - b.index)
    .slice(0, limit)
    .map((result) => result.option);
}

export function loadUniversityCatalog(): Promise<UniversityCatalog> {
  if (!catalogPromise) {
    catalogPromise = fetch("/data/universities.kr.json", { cache: "no-cache" })
      .then(async (response) => {
        if (!response.ok) throw new Error("대학·학과 목록을 불러오지 못했습니다.");
        return (await response.json()) as UniversityCatalog;
      })
      .catch((error) => {
        catalogPromise = null;
        throw error;
      });
  }
  return catalogPromise;
}
