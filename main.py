from openai import OpenAI
from dotenv import load_dotenv
import os
import streamlit as st

load_dotenv()

def _quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'

def question_to_sql(question: str, schema: dict, database: str,
                    schema_name: str, samples: dict) -> str:
    # 1) exact / close match with a sample question
    key = question.strip().lower().rstrip("?.")
    for q, sql in samples.items():
        if key == q.lower():
            return sql

    # 2) LLM (needs OPENAI_API_KEY)
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set OPENAI_API_KEY to answer free-form questions, or choose a sample query."
        )
    table_definitions = []
    for qualified_table, columns in schema.items():
        table_schema, separator, table_name = qualified_table.partition(".")
        if not separator:
            raise ValueError(f"Schema metadata contains an unqualified table: {qualified_table}")
        column_definitions = ", ".join(
            f"{_quote_identifier(name)} {data_type}"
            for name, data_type, *_ in columns
        )
        table_definitions.append(
            f"TABLE {_quote_identifier(table_schema)}."
            f"{_quote_identifier(table_name)} ({column_definitions})"
        )
    ddl = "\n".join(table_definitions)
    available_schemas = sorted(
        {table.partition(".")[0] for table in schema}
    )
    client = OpenAI(api_key=api_key)
    print("LLM invoked for question:", question)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        max_tokens=500,
        messages=[
            {
                "role": "system",
                "content": (
                    "You translate questions into a single read-only PostgreSQL SELECT query. "
                    f"Only query database {database!r}. Available schemas: "
                    f"{', '.join(available_schemas)}. The UI-selected schema "
                    f"{schema_name!r} is only a display preference, not a query restriction. "
                    "Choose the schema based on the table that contains the requested data. "
                    "The table definitions below are authoritative: use only the exact "
                    "fully qualified table and column names listed. Never invent, rename, "
                    "or pluralize a table or column, and fully qualify every table reference. "
                    "Return ONLY the SQL, no markdown, no explanation.\nSchema:\n" + ddl
                ),
            },
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content.strip().strip("`").replace("sql\n", "", 1).strip()

if __name__ == "__main__":
    app = st.App("streamlit_app.py")
    app.run()
