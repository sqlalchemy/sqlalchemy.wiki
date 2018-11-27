\timing

SELECT table_constraints.constraint_name AS table_constraints_constraint_name, 
       table_constraints.constraint_type AS table_constraints_constraint_type, 
       table_constraints.table_name AS table_constraints_table_name, 
       key_column_usage.table_schema AS key_column_usage_table_schema, 
       key_column_usage.table_name AS key_column_usage_table_name, 
       key_column_usage.column_name AS key_column_usage_column_name, 
       key_column_usage.constraint_name AS key_column_usage_constraint_name, 
       constraint_column_usage.table_schema AS constraint_column_usage_table_schema, 
       constraint_column_usage.table_name AS constraint_column_usage_table_name, 
       constraint_column_usage.column_name AS constraint_column_usage_column_name, 
       constraint_column_usage.constraint_name AS constraint_column_usage_constraint_name
FROM information_schema.table_constraints, 
     information_schema.key_column_usage, 
     information_schema.constraint_column_usage
WHERE ((key_column_usage.constraint_name = constraint_column_usage.constraint_name AND 
        constraint_column_usage.constraint_name = table_constraints.constraint_name) AND 
       table_constraints.table_name = 'dipendenti') and table_constraints.table_schema = 'public';
       
SELECT table_constraints.constraint_name AS table_constraints_constraint_name, 
       table_constraints.constraint_type AS table_constraints_constraint_type, 
       table_constraints.table_name AS table_constraints_table_name, 
       key_column_usage.table_schema AS key_column_usage_table_schema, 
       key_column_usage.table_name AS key_column_usage_table_name, 
       key_column_usage.column_name AS key_column_usage_column_name, 
       key_column_usage.constraint_name AS key_column_usage_constraint_name, 
       constraint_column_usage.table_schema AS constraint_column_usage_table_schema, 
       constraint_column_usage.table_name AS constraint_column_usage_table_name, 
       constraint_column_usage.column_name AS constraint_column_usage_column_name, 
       constraint_column_usage.constraint_name AS constraint_column_usage_constraint_name
FROM information_schema.table_constraints 
  JOIN information_schema.constraint_column_usage 
    ON constraint_column_usage.constraint_name = table_constraints.constraint_name 
  JOIN information_schema.key_column_usage 
    ON key_column_usage.constraint_name = constraint_column_usage.constraint_name
WHERE table_constraints.table_name = 'dipendenti' and table_constraints.table_schema = 'public';
