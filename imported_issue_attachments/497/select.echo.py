#hacksrc <unbound method ANSICompiler.visit_select> newsrc:
    def visit_select(self, select, asfrom=False, parens=True, **kwargs):
        tabbing = len(self.stack)*4*" "

        stack_entry = {'select':select}

        if asfrom:
            stack_entry['is_selected_from'] = stack_entry['is_subquery'] = True
        elif self.stack and self.stack[-1].get('select'):
            stack_entry['is_subquery'] = True

        if self.stack and self.stack[-1].get('from'):
            existingfroms = self.stack[-1]['from']
        else:
            existingfroms = None
        froms = select._get_display_froms(existingfroms)

        correlate_froms = util.Set()
        for f in froms:
            correlate_froms.add(f)
            for f2 in f._get_from_objects():
                correlate_froms.add(f2)

        # TODO: might want to propigate existing froms for select(select(select))
        # where innermost select should correlate to outermost
#        if existingfroms:
#            correlate_froms = correlate_froms.union(existingfroms)
        stack_entry['from'] = correlate_froms
        self.stack.append(stack_entry)

        # the actual list of columns to print in theSELECT column list.
        inner_columns = util.OrderedSet()

        for co in select.inner_columns:
            if select.use_labels:
                labelname = co._label
                if labelname is not None:
                    l = co.label(labelname)
                    inner_columns.add(self.process(l))
                else:
                    self.traverse(co)
                    inner_columns.add(self.process(co))
            else:
                l = self.label_select_column(select, co)
                if l is not None:
                    inner_columns.add(self.process(l))
                else:
                    inner_columns.add(self.process(co))

        collist = string.join(inner_columns.difference(util.Set([None])), ', ')

        text = " ".join([tabbing+"SELECT"] + [self.process(x) for x in select._prefixes]) + " "
        text += self.get_select_precolumns(select)
        text += collist

        whereclause = select._whereclause

        from_strings = []
        for f in froms:
            from_strings.append(self.process(f, asfrom=True))

            w = self.get_whereclause(f)
            if w is not None:
                if whereclause is not None:
                    whereclause = sql.and_(w, whereclause)
                else:
                    whereclause = w

        if froms:
            text += "\n"+tabbing+"FROM "
            text += string.join(from_strings, ', ')
        else:
            text += self.default_from()

        if whereclause is not None:
            t = self.process(whereclause)
            if t:
                text += "\n"+tabbing+"WHERE " + t

        group_by = self.process(select._group_by_clause)
        if group_by:
            text += "\n"+tabbing+"GROUP BY " + group_by

        if select._having is not None:
            t = self.process(select._having)
            if t:
                text += "\n"+tabbing+"HAVING " + t

        text += self.order_by_clause(select)
        text += (select._limit or select._offset) and self.limit_clause(select) or ""
        text += self.for_update_clause(select)

        self.stack.pop(-1)

        if asfrom and parens:
            return "(\n" + text + "\n"+tabbing[:-4]+")"
        else:
            return text

#hacksrc <unbound method ANSICompiler.visit_compound_select> newsrc:
    def visit_compound_select(self, cs, asfrom=False, parens=True, **kwargs):
        tabbing = len(self.stack)*4*" "
        stack_entry = {'select':cs}

        if asfrom:
            stack_entry['is_selected_from'] = stack_entry['is_subquery'] = True
        elif self.stack and self.stack[-1].get('select'):
            stack_entry['is_subquery'] = True
        self.stack.append(stack_entry)

        text = string.join([self.process(c, asfrom=asfrom, parens=False) for c in cs.selects], " " + "\n"+tabbing + cs.keyword + "\n")
        group_by = self.process(cs._group_by_clause, asfrom=asfrom)
        if group_by:
            text += "\n"+tabbing+"GROUP BY " + group_by

        text += self.order_by_clause(cs)
        text += (cs._limit or cs._offset) and self.limit_clause(cs) or ""

        self.stack.pop(-1)

        if asfrom and parens:
            return "(\n" + text + "\n"+tabbing[:-4]+")"
        else:
            return text

###### example result ########################
SELECT p_union.man2 AS p_union_man2, p_union."B_data" AS "p_union_B_data", p_union.name AS p_union_name, p_union.i_d AS p_union_i_d, p_union.atype AS p_union_atype, p_union.other_id AS p_union_other_id, p_union."D_info" AS "p_union_D_info"
FROM (
        SELECT CAST(NULL AS TEXT) AS man2, anon_1.name AS name, anon_1.i_d AS i_d, anon_1.atype AS atype, CAST(NULL AS INTEGER) AS other_id, CAST(NULL AS TEXT) AS "B_data", CAST(NULL AS TEXT) AS "D_info"
        FROM (
            SELECT "A".i_d AS i_d, "A".name AS name, "A".atype AS atype
            FROM "A"
            WHERE "A".atype = ?
        ) AS anon_1
    UNION ALL
        SELECT "C".man2 AS man2, "A".name AS name, "C".i_d AS i_d, "A".atype AS atype, CAST(NULL AS INTEGER) AS other_id, "B"."B_data" AS "B_data", CAST(NULL AS TEXT) AS "D_info"
        FROM "A" JOIN "B" ON "A".i_d = "B".i_d JOIN "C" ON "B".i_d = "C".i_d
    UNION ALL
        SELECT CAST(NULL AS TEXT) AS man2, anon_2.name AS name, anon_2.i_d AS i_d, anon_2.atype AS atype, CAST(NULL AS INTEGER) AS other_id, anon_2."B_data" AS "B_data", CAST(NULL AS TEXT) AS "D_info"
        FROM (
            SELECT "A".i_d AS i_d, "A".name AS name, "A".atype AS atype, "B".i_d AS i_d, "B"."B_data" AS "B_data"
            FROM "A" JOIN "B" ON "A".i_d = "B".i_d
            WHERE "A".atype = ?
        ) AS anon_2
    UNION ALL
        SELECT CAST(NULL AS TEXT) AS man2, "A".name AS name, "D".i_d AS i_d, "A".atype AS atype, "D".other_id AS other_id, CAST(NULL AS TEXT) AS "B_data", "D"."D_info" AS "D_info"
        FROM "A" JOIN "D" ON "D".i_d = "A".i_d
) AS p_union ORDER BY p_union.oid
