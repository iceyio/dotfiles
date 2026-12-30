return {
  {
    "AlexandrosAlexiou/kotlin.nvim",
    ft = { "kotlin" },
    dependencies = {
      "mason.nvim",
      "mason-lspconfig.nvim",
      { "stevearc/oil.nvim", opts = {} },
    },
    config = function()
      require("kotlin").setup({
        root_markers = { "gradlew", ".git", "mvnw", "settings.gradle" },
        jre_path = nil,
        jvm_args = { "-Xmx4g" },
      })
    end,
  },
  {
    "mason-org/mason.nvim",
    opts = {
      ensure_installed = { "ktlint" },
    },
  },
  {
    "stevearc/conform.nvim",
    opts = {
      formatters_by_ft = {
        kotlin = { "ktlint" },
      },
    },
  },
}
