CREATE SCHEMA IF NOT EXISTS pharma_case;
SET LOCAL search_path = pharma_case, pg_catalog;
CREATE TABLE IF NOT EXISTS posting (
 source_row integer PRIMARY KEY, material text NOT NULL, plant text NOT NULL,
 storage_location text, movement_type text NOT NULL, posting_date date NOT NULL,
 quantity numeric NOT NULL, base_unit_of_measure text NOT NULL, currency text NOT NULL,
 minor bigint NOT NULL, supplier text, purchase_order text, consumption text, receipt_indicator text,
 material_doc_year text, material_document text, material_doc_item text, debit_credit_ind text,
 UNIQUE(material_doc_year,material_document,material_doc_item),
 CHECK ((debit_credit_ind='S' AND quantity>=0 AND minor>=0)
 OR (debit_credit_ind='H' AND quantity<=0 AND minor<=0))
);
TRUNCATE posting;
-- The Python loader streams a named subset via COPY FROM STDIN here.
