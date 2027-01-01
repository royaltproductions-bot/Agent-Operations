"""Phone layout for the list pages: each company becomes a block with its details under it, so nothing runs off the screen."""


def phone_css(labels, drop=()):
    """labels: {column number: text shown in front of the value}; drop: columns hidden on phones."""
    css = "".join(f'td:nth-child({n})::before{{content:"{t}: ";color:#b6adcb}}' for n, t in labels.items())
    css += "".join(f"td:nth-child({n}){{display:none}}" for n in drop)
    return ("@media(max-width:600px){table,tbody,tr{display:block}tr[hidden],thead,tr:has(th){display:none}"
            "tr{padding:12px;border-bottom:1px solid #2c2448}td{display:block;padding:2px 0;border:0;overflow-wrap:anywhere}" + css + "}")
