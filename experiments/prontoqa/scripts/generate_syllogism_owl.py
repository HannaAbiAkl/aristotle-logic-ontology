import pandas as pd
import re


def escape_ttl(s):
    """Escape special characters for valid Turtle string literals."""
    if pd.isna(s):
        return ""
    s = str(s).strip()
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\r\n', ' ')
        .replace('\n', ' ')
        .replace('\r', ' ')
    )
    s = re.sub(r'\s+', ' ', s)
    return s


def is_denial(text):
    """Classify an assertion as Denial if negation cues are present, else Affirmation."""
    t = text.lower()
    neg_patterns = [
        r'\bnot\b', r'\bno\b', r'\bnever\b', r'\bnone\b', r'\bneither\b',
        r'\bnor\b', r"\bisn't\b", r"\baren't\b", r"\bwasn't\b", r"\bweren't\b",
        r"\bdon't\b", r"\bdoesn't\b", r"\bdidn't\b", r"\bwon't\b", r"\bcan't\b",
        r"\bcannot\b", r"\bwithout\b"
    ]
    return any(re.search(p, t) for p in neg_patterns)


def extract_terms(sentence):
    """Heuristic extraction of subject, predicate, and universal flag from an English assertion."""
    s = sentence.strip().rstrip('.!?')
    lower = s.lower()
    universal = "true" if re.match(r'^(all|every|each|any|no|none)\b', lower) else "false"
    
    # Split on common copulas / main verbs
    split_pattern = re.compile(
        r'\s+(is not|are not|was not|were not|will not be|is|are|was|were|will be|can|cannot|have|has|had|do not|does not|did not)\s+',
        re.IGNORECASE
    )
    m = split_pattern.search(s)
    if m:
        subj = s[:m.start()].strip()
        pred = s[m.end():].strip()
    else:
        words = s.split()
        mid = max(1, len(words) // 2)
        subj = " ".join(words[:mid])
        pred = " ".join(words[mid:])
    
    # Clean leading articles/quantifiers for term text
    subj_clean = re.sub(
        r'^(all|every|each|any|some|no|a|an|the)\s+',
        '',
        subj,
        flags=re.IGNORECASE
    ).strip()
    if not subj_clean:
        subj_clean = subj or "subject"
    if not pred:
        pred = "predicate"
    return subj_clean, pred, universal


def slug(s, fallback="item"):
    """Create a URI-safe identifier snippet from text."""
    s = re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_')
    return s[:40] if s else fallback


def generate_syllogism_owl(row):
    """Generate the Turtle (TTL) ABox instantiation for a single DataFrame row."""
    ex_id = row['id'] if ('id' in row and pd.notna(row['id'])) else row.name
    prefix_id = f"ex{ex_id}"
    
    raw_premises = str(row['theory']) if pd.notna(row['theory']) else ""
    premise_lines = [p.strip() for p in re.split(r'[\r\n]+', raw_premises) if p.strip()]
    conclusion_text = str(row['question']).strip() if pd.notna(row['question']) else ""
    
    # Ensure at least 1 premise line
    if not premise_lines:
        premise_lines = [""]
        
    lines = [
        "@prefix : <http://example.org/aristotle-logical-concepts#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        ""
    ]
    
    # Build assertion and term metadata
    p_uris = []
    subj_uris = []
    pred_uris = []
    
    for idx, p_text in enumerate(premise_lines, start=1):
        p_uri = f":Premise_{prefix_id}_{idx}"
        p_uris.append(p_uri)
        subj, pred, univ = extract_terms(p_text)
        subj_uri = f":Term_{prefix_id}_P{idx}_S_{slug(subj)}"
        pred_uri = f":Term_{prefix_id}_P{idx}_P_{slug(pred)}"
        subj_uris.append((subj_uri, subj, univ, p_uri))
        pred_uris.append((pred_uri, pred, "true", p_uri))
        
    c_uri = f":Conclusion_{prefix_id}"
    c_type = ":Denial" if is_denial(conclusion_text) else ":Affirmation"
    c_subj, c_pred, c_univ = extract_terms(conclusion_text)
    c_subj_uri = f":Term_{prefix_id}_C_S_{slug(c_subj)}"
    c_pred_uri = f":Term_{prefix_id}_C_P_{slug(c_pred)}"
    subj_uris.append((c_subj_uri, c_subj, c_univ, c_uri))
    pred_uris.append((c_pred_uri, c_pred, "true", c_uri))
    
    # Assign Extreme / MiddleTerm roles
    ext_major_uri = c_pred_uri
    ext_minor_uri = c_subj_uri
    mid_uri = subj_uris[0][0]
    for u, txt, _, _ in subj_uris[:-1] + pred_uris[:-1]:
        if u not in (ext_major_uri, ext_minor_uri):
            mid_uri = u
            break
            
    # Output Terms
    lines.append("# Terms (Subject/Predicate & Extreme/MiddleTerm)")
    for u, txt, univ, a_uri in subj_uris:
        roles = [":Subject"]
        if u in (ext_major_uri, ext_minor_uri):
            roles.append(":Extreme")
        elif u == mid_uri:
            roles.append(":MiddleTerm")
        lines.append(f"{u} rdf:type {' , '.join(roles)} ;")
        lines.append(f'    :textOfTerm "{escape_ttl(txt)}"^^xsd:string ;')
        lines.append(f'    :universal "{univ}"^^xsd:boolean ;')
        lines.append(f"    :subjectComponentOfAssertion {a_uri} .")
        lines.append("")
        
    for u, txt, univ, a_uri in pred_uris:
        roles = [":Predicate"]
        if u in (ext_major_uri, ext_minor_uri):
            roles.append(":Extreme")
        elif u == mid_uri:
            roles.append(":MiddleTerm")
        lines.append(f"{u} rdf:type {' , '.join(roles)} ;")
        lines.append(f'    :textOfTerm "{escape_ttl(txt)}"^^xsd:string ;')
        lines.append(f'    :universal "true"^^xsd:boolean ;')
        lines.append(f"    :predicateComponentOfAssertion {a_uri} .")
        lines.append("")
        
    # Output Assertions (Premises & Conclusion)
    lines.append("# Assertions (Premises & Conclusion)")
    mood_uri = f":Mood_{prefix_id}"
    for p_uri, p_text in zip(p_uris, premise_lines):
        p_type = ":Denial" if is_denial(p_text) else ":Affirmation"
        lines.append(f"{p_uri} rdf:type :Premise , {p_type} ;")
        lines.append(f'    :textOfAssertion "{escape_ttl(p_text)}"^^xsd:string ;')
        lines.append(f"    :premiseHasExtreme {ext_major_uri} , {ext_minor_uri} ;")
        lines.append(f"    :premiseHasMiddleTerm {mid_uri} ;")
        lines.append(f"    :premiseHasMood {mood_uri} ;")
        lines.append(f"    :deduction {c_uri} .")
        lines.append("")
        
    lines.append(f"{c_uri} rdf:type :Conclusion , {c_type} ;")
    lines.append(f'    :textOfAssertion "{escape_ttl(conclusion_text)}"^^xsd:string .')
    lines.append("")
    
    # Relators, Mode & Proof
    lines.append("# Relators, Mode & Proof")
    fig_uri = f":Figure_{prefix_id}"
    syl_uri = f":Syllogism_{prefix_id}"
    proof_uri = f":Proof_{prefix_id}"
    
    lines.append(f"{fig_uri} rdf:type :Figure ;")
    lines.append(f"    :figureMediatesExtreme {ext_major_uri} , {ext_minor_uri} ;")
    lines.append(f"    :figureMediatesMiddleTerm {mid_uri} .")
    lines.append("")
    
    p_list_str = " , ".join(p_uris)
    lines.append(f"{syl_uri} rdf:type :Syllogism ;")
    lines.append(f"    :syllogismMediatesPremise {p_list_str} ;")
    lines.append(f"    :syllogismMediatesConclusion {c_uri} .")
    lines.append("")
    
    lines.append(f"{mood_uri} rdf:type :Mood ;")
    lines.append(f"    :characterizesSyllogism {syl_uri} ;")
    lines.append(f"    :moodHasProof {proof_uri} .")
    lines.append("")
    
    lines.append(f"{proof_uri} rdf:type :Proof .")
    
    return "\n".join(lines)


def process_csv(input_path, output_path):
    df = pd.read_csv(input_path)
    # add id column
    df.insert(0, 'id', 'prontoqa_' + pd.Series(range(1, len(df) + 1), index=df.index).astype(str))
    df = df.rename(columns={'answer': 'label'})
    df['syllogism-owl'] = df.apply(generate_syllogism_owl, axis=1)
    df = df[['syllogism-owl', 'label']]
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Saved {output_path} with shape {df.shape}")


if __name__ == "__main__":
    process_csv("C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_test_updated.csv", "prontoqa_test_owl.csv")
    process_csv("C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_val_updated.csv", "prontoqa_val_owl.csv")
    process_csv("C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_train_updated.csv", "prontoqa_train_owl.csv")