from dataportal.ingest.feature.parsing import (
    decode_gff_value,
    parse_gff_attributes,
    parse_gene_gff_annotations,
)
from dataportal.services.core.gene_response_mapper import hit_dict_to_gene_response


def test_percent_escapes_become_comma_and_percent():
    assert decode_gff_value("Glycosyltransferase%2C group 2 family protein") == (
        "Glycosyltransferase, group 2 family protein"
    )
    assert decode_gff_value("7%2C8-dihydroneopterin aldolase") == ("7,8-dihydroneopterin aldolase")
    assert (
        decode_gff_value("Pseudogene candidate. Reason(s):ORF is 144.5%25 of the average length")
        == "Pseudogene candidate. Reason(s):ORF is 144.5% of the average length"
    )


def test_decode_leaves_plain_text_and_backslash_escapes_unchanged():
    plain = "Chromosomal replication initiator protein DnaA"
    assert decode_gff_value(plain) == plain
    assert decode_gff_value("7\\,8-dihydroneopterin aldolase") == (
        "7\\,8-dihydroneopterin aldolase"
    )
    assert decode_gff_value("100% complete") == "100% complete"
    assert decode_gff_value(None) is None
    decoded = "7,8-dihydroneopterin aldolase"
    assert decode_gff_value(decoded) == decoded


def test_attribute_split_decodes_values_and_keeps_list_commas():
    raw = (
        "ID=BU_2243B_00005;product=3'%2C5'-cyclic AMP;"
        "pfam=PF00308,PF08299;uf_prot_rec_fullname="
        "Riboflavin biosynthesis protein RibBA,3%2C4-dihydroxy-2-butanone 4-phosphate synthase"
    )
    attrs = parse_gff_attributes(raw)
    assert attrs["product"] == "3',5'-cyclic AMP"
    assert attrs["pfam"] == "PF00308,PF08299"
    assert attrs["uf_prot_rec_fullname"] == (
        "Riboflavin biosynthesis protein RibBA,3,4-dihydroxy-2-butanone 4-phosphate synthase"
    )
    parsed = parse_gene_gff_annotations(attrs)
    assert "uf_prot_rec_fullname" not in parsed


def test_gene_response_decodes_text_already_stored_in_elasticsearch():
    gene = hit_dict_to_gene_response(
        {
            "locus_tag": "BU_2243B_00007",
            "isolate_name": "BU_2243B",
            "product": "Glycosyltransferase%2C group 2 family protein",
            "pfam": ["PF00308", "PF08299"],
            "kegg": ["ko:K02313"],
            "uf_prot_rec_fullname": "7%2C8-dihydroneopterin aldolase",
            "uf_prot_alt_fullname": "7%2C8-dihydroneopterin aldolase",
            "note": "ORF is 144.5%25 of the average length",
            "start": 1,
            "end": 1386,
        }
    )
    assert gene.product == "Glycosyltransferase, group 2 family protein"
    assert gene.pfam == ["PF00308", "PF08299"]
    assert gene.kegg == ["ko:K02313"]
    assert gene.locus_tag == "BU_2243B_00007"
    assert gene.start_position == 1
    assert gene.uf_prot_rec_fullname == "7,8-dihydroneopterin aldolase"
    assert gene.unifire.protein_fullname == "7,8-dihydroneopterin aldolase"
    assert gene.unifire.alt_protein_fullname == "7,8-dihydroneopterin aldolase"
    assert gene.metadata.note == "ORF is 144.5% of the average length"
