# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Select already produced native CS01–06 proofs for canonical packaging."""
from pathlib import Path
from shutil import copytree
import argparse

import author

def promote():
    current=author.package_dir()
    assert current.name=="canonical" and current.parent.resolve()==author.HERE
    retained=author.HERE/"retained-provisional-separation"
    proofs=author.HERE/"proof-d"/"geometry-probe"
    assert (proofs/"source-leaf.hmc").is_file()
    assert (proofs/"source.vibe").read_text(encoding="utf8")==author.overlay_vibe()[0]

    dissection=author.HERE/"proof-c"/"dissection"
    assert (dissection/"source-leaf.hmc").is_file()
    for i in range(4):
        source=author.HERE/("proof-c" if i==0 else "proof-a")/f"native-field-{i}"
        assert source.joinpath("source.vibe").read_text(encoding="utf8")==author.overlay_vibe(i)[0]
        field=source/"export"/f"{author.source_name(i)}.sdfb"
        assert author.field_probe(field,i)["pass"]
    if not retained.exists():
        retained.mkdir()
        current.rename(retained/"canonical")
        old_handoff=author.HERE/"producer-handoff.json"
        if old_handoff.exists():
            old_handoff.rename(retained/"producer-handoff-original.json")
    for i in range(4):
        source=author.HERE/("proof-c" if i==0 else "proof-a")/f"native-field-{i}"
        destination=current/"section-sources"/author.source_name(i)
        if not destination.exists():
            copytree(source,destination)
    for name,source in (("geometry-probe",proofs),("dissection-source",dissection)):
        if not (current/name).exists():
            copytree(source,current/name)

    # The original pinned renderer operated on these unchanged standalone leaves
    # in the canonical frame. Reuse each view only when input bytes still match.
    for group,new,keys in (
        ("stage-preview",proofs/"export"/"stages",author.STAGES),
        ("dissection-preview",dissection/"export"/"dissection",(
            "zygote-pronuclei","free-blastocyst-embryonic-pole","attachment-pole-and-blastocoel",
            "bilaminar-amnion-primary-yolk","chorionic-cavity-and-stalk-relief")),
    ):
        member_dir="stages" if group=="stage-preview" else "dissection"
        for key in keys:
            old=retained/"canonical"
            preview=old/group/key
            before=old/"export"/member_dir/f"{key}.10d"
            after=new/f"{key}.10d"
            target=current/group/key
            if not target.exists() and preview.is_dir() and author.sha(before)==author.sha(after):
                copytree(preview,target)

if __name__=="__main__":
    promote()
