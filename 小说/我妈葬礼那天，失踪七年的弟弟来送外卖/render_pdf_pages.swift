import AppKit
import Foundation
import PDFKit

guard CommandLine.arguments.count == 3 else {
    fputs("usage: swift render_pdf_pages.swift input.pdf output_dir\n", stderr)
    exit(2)
}

let input = URL(fileURLWithPath: CommandLine.arguments[1])
let outputDir = URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true)
try FileManager.default.createDirectory(at: outputDir, withIntermediateDirectories: true)

guard let document = PDFDocument(url: input) else {
    fputs("could not open pdf\n", stderr)
    exit(1)
}

let scale: CGFloat = 2.0

for index in 0..<document.pageCount {
    guard let page = document.page(at: index) else { continue }
    let box = page.bounds(for: .mediaBox)
    let image = page.thumbnail(
        of: CGSize(width: box.width * scale, height: box.height * scale),
        for: .mediaBox
    )

    guard let tiff = image.tiffRepresentation,
          let rep = NSBitmapImageRep(data: tiff),
          let data = rep.representation(using: .png, properties: [:]) else {
        fputs("could not encode page \(index + 1)\n", stderr)
        exit(1)
    }

    let output = outputDir.appendingPathComponent(String(format: "page-%02d.png", index + 1))
    try data.write(to: output)
}

print("rendered_pages=\(document.pageCount)")
