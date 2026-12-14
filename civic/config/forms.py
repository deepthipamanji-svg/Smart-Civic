class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if getattr(field.widget, "input_type", "") == "select" else "form-control"
            field.widget.attrs["class"] = css
