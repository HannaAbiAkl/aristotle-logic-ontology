# aristotle-logic-ontology
OWL 2 implementation of Aristotle's Logic Ontology.

The most influential classical logical system was elaborated by Aristotle (384-322 BC) in his work Organon. This system:
- is centered around the concept of syllogism (deduction)
- is term logic, because analyses the relation, categorization of terms
- focuses on universal terms, thus reflecting the basic principle of Aristotle’s philosophy, that of knowledge is about universals

## Scope
The ontology is a reconstruction of the OntoUML design [[1]](#ref-1) preserving all classes, hierarchies, {disjoint, complete} generalization sets, properties, attributes, and cardinality restrictions. The format is Turtle to ensure portability and usage.

## Architecture
The ontology is built from the following architectural diagram [[2]](#ref-2)
![alt text for screen readers](https://github.com/HannaAbiAkl/aristotle-logic-ontology/blob/main/ontology_diagram.png "Diagram")

## Artefacts
- `ontology.ttl` is the full ontology representing classes and properties.
- `dataset_example.ttl` is an example of Syllogism instance and a guideline to initialize data for ontology-based reasoning and grounding.
- `docs` contains the ontology documentation generated with LODE [[3]](#ref-3)

## References
1. <span id=ref-1>ontouml-models/models/aristotle-ontology2019/ontology.ttl at master · OntoUML/ontouml-models. (n.d.). GitHub. https://github.com/OntoUML/ontouml-models/blob/master/models/aristotle-ontology2019/ontology.ttl</span>
2. <span id=ref-2>Komáromi, A. L. (2021, December 17). [1.3.9] Ontological Structure of Aristotelian Logic. Philosophy Models. https://philosophy-models.blog/2019/01/28/ontological-structure-of-aristotelian-logic/</span>
3. <span id=ref-3>LODE 2.0. (n.d.). https://lode.opencitations.net/</span>