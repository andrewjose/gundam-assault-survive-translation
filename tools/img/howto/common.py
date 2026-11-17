"""Shared header pieces for the HOW TO page specs."""
NAMES = {
    'noel': ('sha1:d462cc7b43538241cf2ac5032a096e55c8078f0f', "Noel Anderson"),
    'charlotte': ('sha1:0aee834733a9c19da1d64b2107659091e017099d', "Charlotte Hebner"),
    'hoa': ('sha1:aaa63f61c0118bff6304c383f54ecd2aac012b0b', "Hoa Blanchette"),
    'soldier': ('sha1:2d831f96d9af2255da5f82cf547600a462c41eed', "Female Soldier"),
    'ellen': ('sha1:d20821ab30074e3865d4c0b7c220b4ade80ee1bc', "Ellen Rochefil"),
    'ann': ('sha1:8527049c0ad2fea782ce81db921f4e59be14394e', "Ann Freeberg"),
    'miyu': ('sha1:7f4a4c3dbecb4a964f59bebb95390288dd670398', "Miyu Takizawa"),
    'maureen': ('sha1:be2cfe6f5ac49081802b3c01785ff378901ba726', "Maureen Kitamura"),
    'yuki': ('sha1:6fcc0bb2d5664a772a24f55fbd9bedb3536795b7', "Yuki Nakasato"),
}
CATS = {
    'pilot': ('sha1:b37df19ef8ff2e38ba9fca455cd5bdca75947f0c', "PILOTS"),
    'situation': ('sha1:c798f0fa162f2c2be239926d08de90147f6901b5', "SITUATIONS"),
    'prep': ('sha1:80840133cfbab8b9264cefd9b1fc770b1d031c50', "SORTIE PREP"),
    'net': ('sha1:f97cb6b6c6a7dbf07fc6cda0ef2ad8e777ebe9a5', "NETWORK"),
    'tac': ('sha1:d285f346ed55fc24f72203b4b092dd37a96adfef', "TACTICS"),
    'shop': ('sha1:73b87d6b76c99b711dd5ad9fd37c69d5ffd2935b', "SHOP"),
    'option': ('sha1:6e0510a6658f5dba496be190c0af31b23488ed27', "OPTIONS"),
}

def hdr(title_jp, title_en, cat=None, name=None, title_clear=(), title_extra=None):
    regs = []
    if title_en is not None:
        r = dict(id='title', jp=title_jp, en=title_en, erase=[80, 9, 293, 34], box=[83, 9, 293, 34],
                 style='title', pol='dark', clear=list(title_clear))
        if title_extra: r.update(title_extra)
        regs.append(r)
    if name:
        jp, en = NAMES[name]
        regs.append(dict(id='name', jp=jp, en=en, erase=[57, 36, 151, 47], box=[60, 36, 151, 47],
                         style='name', pol='light'))
    if cat:
        jp, en = CATS[cat]
        regs.append(dict(id='tab', jp=jp, en=en, erase=[298, 22, 368, 35], box=[303, 22, 357, 35],
                         style='tab', align='center', pol='light'))
    return regs
