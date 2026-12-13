DO $$
BEGIN
 IF NOT EXISTS (SELECT FROM posting) OR EXISTS (
 SELECT FROM posting WHERE currency <> 'INR' OR movement_type NOT IN
 ('101','102','161','201','202','261','301','309','311','321','641')
 OR material_doc_year IS NULL OR material_document IS NULL OR material_doc_item IS NULL
 OR debit_credit_ind IS NULL) THEN
 RAISE EXCEPTION 'Invalid posting scope';
 END IF;
END $$;
