require "anthropic"
require "json"
require "pdf-reader"

FIELDS = %w[freelancer invoice_number invoice_date due_date currency net_amount tax_rate tax_amount total iban].freeze

# Returns the fields of one PDF invoice as a hash. Fields that are not on the invoice are nil.
def read_invoice(path)
  text = PDF::Reader.new(path).pages.map(&:text).join("\n")
  message = Anthropic::Client.new.messages.create(
    model: "claude-sonnet-5-6",
    max_tokens: 3000,
    messages: [
      {
        role: "user",
        content: "Read this invoice. Return only a JSON object with the keys #{FIELDS.join(', ')}. " \
                 "Write dates as YYYY-MM-DD and amounts as plain numbers. Use null if a field is missing.\n\n#{text}"
      }
    ]
  )
  JSON.parse(message.content.find { |block| block.type == :text }.text)
end
