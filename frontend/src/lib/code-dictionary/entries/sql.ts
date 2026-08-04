/**
 * SQL(sqlite3) 사전 엔트리 — 8장 "SQL for AI"는 파이썬 표준 라이브러리
 * sqlite3로 질의를 실행하므로(방언 중립 표준 SQL), 사전도 sqlite3 모듈
 * API를 대상으로 한다. SQL 키워드(SELECT·WHERE·JOIN 등)는 삼중따옴표
 * 문자열 안에 있어 코드 토크나이저가 애초에 클릭 대상으로 잡지 않는다
 * (PyCode.tsx TOKEN_RE — 문자열 내부는 구조적으로 비활성).
 *
 * Connection과 Cursor 메소드는 한 수신자 root("Connection")로 묶는다 —
 * 두 객체가 실습 코드에서 자주 같은 변수(con)로 섞여 쓰이고, ndarray.ts가
 * numpy/PyTorch를 대표 키로 묶은 것과 같은 단순화다.
 *
 * 저작 규칙은 numpy.ts 상단 주석 참조.
 */

import type { ApiDictionaryEntry } from "../types";

export const SQL_ENTRIES: ApiDictionaryEntry[] = [
  {
    key: "sqlite3",
    displayName: "sqlite3",
    library: "sql",
    kind: "library",
    summary: "파일 없이 메모리에서도 동작하는 가벼운 SQL 데이터베이스 모듈입니다.",
    purpose:
      "설치 없이 SQL을 직접 실행해 보려고 불러옵니다. 파이썬에 기본 내장돼 있고 메모리에서도 동작해서, 서버를 띄우지 않고 표를 만들고 질의를 날려 볼 수 있습니다. 여기서 익힌 SQL 문법은 실무 데이터베이스에도 거의 그대로 통합니다.",
    typicalUses: [
      "연습용 데이터베이스 만들기",
      "SELECT·JOIN 등 질의 실행",
      "질의 결과를 파이썬으로 받기",
    ],
    importForms: ["import sqlite3"],
    caution: "실무 SQL 문법과 거의 같아, 여기서 배운 질의는 다른 DB(PostgreSQL 등)에도 대체로 통합니다.",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html",
  },
  {
    key: "sqlite3.connect",
    displayName: "sqlite3.connect",
    library: "sql",
    kind: "function",
    summary: "데이터베이스에 연결합니다 — ':memory:'를 주면 메모리에서만 동작합니다.",
    signature: "sqlite3.connect(database)",
    parameters: [{ name: "database", meaning: "파일 경로, 또는 ':memory:'(임시 메모리 DB)" }],
    returns: "Connection(연결) 객체를 돌려줍니다.",
    example: "con = sqlite3.connect(':memory:')",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.connect",
    related: ["Connection.cursor"],
  },
  {
    key: "Connection.cursor",
    displayName: ".cursor",
    library: "sql",
    kind: "method",
    summary: "SQL 질의를 실행할 커서(작업 도구)를 만듭니다.",
    signature: "con.cursor()",
    returns: "Cursor 객체를 돌려줍니다 — 이 객체로 질의를 실행합니다.",
    example: "cur = con.cursor()",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.cursor",
    related: ["Connection.execute"],
  },
  {
    key: "Connection.execute",
    displayName: ".execute",
    library: "sql",
    kind: "method",
    summary: "SQL 문장 하나를 실행합니다.",
    signature: "cur.execute(sql, parameters=())",
    parameters: [{ name: "parameters", meaning: "SQL의 ? 자리에 안전하게 채울 값들" }],
    example: "cur.execute('SELECT * FROM users WHERE id = ?', (1,))",
    caution: "값을 문자열 f-string으로 직접 끼워 넣지 않고 ? 자리표시자를 씁니다 — SQL 인젝션을 막는 안전한 방법입니다.",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.execute",
    related: ["Connection.executemany", "Connection.fetchall"],
  },
  {
    key: "Connection.executemany",
    displayName: ".executemany",
    library: "sql",
    kind: "method",
    summary: "같은 SQL 문장을 여러 값 묶음에 대해 반복 실행합니다 — 여러 행을 한 번에 넣을 때 씁니다.",
    signature: "cur.executemany(sql, seq_of_parameters)",
    example: "cur.executemany('INSERT INTO t VALUES (?, ?)', rows)",
    caution: "for문으로 execute()를 여러 번 부르는 것보다 executemany가 더 빠르고 짧습니다.",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.executemany",
  },
  {
    key: "Connection.executescript",
    displayName: ".executescript",
    library: "sql",
    kind: "method",
    summary: "세미콜론(;)으로 구분된 여러 SQL 문장을 한 번에 실행합니다 — 주로 테이블 생성에 씁니다.",
    signature: "cur.executescript(sql_script)",
    example: "cur.executescript('''\n  CREATE TABLE users (id INTEGER, name TEXT);\n  CREATE TABLE events (id INTEGER, user_id INTEGER);\n''')",
    caution: "execute()와 달리 ? 자리표시자로 값을 안전하게 넣을 수 없습니다 — 스키마 정의처럼 고정된 문장에만 씁니다.",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.executescript",
  },
  {
    key: "Connection.fetchall",
    displayName: ".fetchall",
    library: "sql",
    kind: "method",
    summary: "질의 결과 행을 전부 한 번에 가져옵니다.",
    signature: "cur.fetchall()",
    returns: "행(튜플)들의 리스트를 돌려줍니다.",
    example: "cur.execute('SELECT * FROM users')\nrows = cur.fetchall()",
    caution: "결과가 아주 많을 때는 fetchall 대신 fetchone을 반복하거나 cur를 직접 순회하는 것이 메모리에 유리합니다.",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.fetchall",
    related: ["Connection.fetchone"],
  },
  {
    key: "Connection.fetchone",
    displayName: ".fetchone",
    library: "sql",
    kind: "method",
    summary: "질의 결과에서 행을 하나만 가져옵니다.",
    signature: "cur.fetchone()",
    returns: "행 하나(튜플), 더 없으면 None.",
    example: "cur.execute('SELECT COUNT(*) FROM users')\ncur.fetchone()   # → (5,)",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.fetchone",
    related: ["Connection.fetchall"],
  },
  {
    key: "Connection.commit",
    displayName: ".commit",
    library: "sql",
    kind: "method",
    summary: "지금까지의 변경(삽입·수정·삭제)을 데이터베이스에 실제로 확정합니다.",
    signature: "con.commit()",
    example: "cur.execute('INSERT INTO users VALUES (1, \"a\")')\ncon.commit()",
    caution: "commit을 안 하면 변경 내용이 저장되지 않고 사라질 수 있습니다(특히 파일 DB에서).",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.commit",
  },
  {
    key: "Connection.close",
    displayName: ".close",
    library: "sql",
    kind: "method",
    summary: "데이터베이스 연결을 닫습니다.",
    signature: "con.close()",
    example: "con.close()",
    officialDocsUrl: "https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.close",
  },
];
