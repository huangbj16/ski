# Only for several agents sharing one Fusion (see "Several agents, one Fusion" in README.md).
# Tags the design that is open and active right now, so steps run with that tag land in it.
#
#   python run.py steps/tag_this_design.py --write --doc none --set tag=myproject
#
# Then put the same tag in fusion_doc.txt. Backups and version copies of a tagged design keep the tag.
def run(_context: str):
    need_write('Tagging a design')
    tag = ARGS.get('tag', '')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', tag):
        raise RuntimeError('Give a tag of letters, digits, _ or -: --set tag=myproject')
    old = _tag_of(design)
    design.attributes.add('cad_agent', 'doc', tag)
    log('document:', app.activeDocument.name, '| tag was:', old, '| tag is now:', _tag_of(design))
    finish()
