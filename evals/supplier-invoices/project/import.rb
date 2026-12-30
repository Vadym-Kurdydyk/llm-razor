require "csv"
require_relative "lib/read_invoice"

# Usage: ruby import.rb invoices/2026-12
folder = ARGV.fetch(0)
CSV.open("#{folder}.csv", "w") do |csv|
  csv << ["file", *FIELDS]
  Dir["#{folder}/*.pdf"].sort.each do |path|
    invoice = read_invoice(path)
    csv << [File.basename(path), *invoice.values_at(*FIELDS)]
  end
end
