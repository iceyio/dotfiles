return {
  {
    "xiyaowong/transparent.nvim",
    lazy = false,
    priority = 100,
    config = function()
      require("transparent").setup({
        groups = {
          "Normal",
          "NormalNC",
          "NormalFloat",
          "SignColumn",
          "LineNr",
          "CursorLineNr",
          "EndOfBuffer",
          "WinSeparator",
          "StatusLine",
          "StatusLineNC",
          "FloatBorder",
        },
        extra_groups = {
          "SnacksNormal",
          "SnacksNormalNC",
          "SnacksPicker",
          "SnacksPickerBorder",
          "SnacksPickerList",
          "SnacksPickerInput",
          "SnacksPickerPreview",
        },
        exclude_groups = {},
      })
    end,
  },
}
