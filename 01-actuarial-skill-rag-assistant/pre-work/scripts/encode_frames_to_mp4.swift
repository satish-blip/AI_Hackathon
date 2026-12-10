import Foundation
import AVFoundation
import CoreGraphics
import ImageIO

guard CommandLine.arguments.count >= 4 else {
    fputs("Usage: swift encode_frames_to_mp4.swift <frames_dir> <output_mp4> <fps>\n", stderr)
    exit(2)
}

let framesDir = URL(fileURLWithPath: CommandLine.arguments[1])
let outputURL = URL(fileURLWithPath: CommandLine.arguments[2])
let fps = Int32(CommandLine.arguments[3]) ?? 24

let fm = FileManager.default
let files = try fm.contentsOfDirectory(at: framesDir, includingPropertiesForKeys: nil)
    .filter { $0.pathExtension.lowercased() == "png" }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }

guard !files.isEmpty else {
    fputs("No PNG frames found in \(framesDir.path)\n", stderr)
    exit(1)
}

guard let firstSrc = CGImageSourceCreateWithURL(files[0] as CFURL, nil),
      let firstImg = CGImageSourceCreateImageAtIndex(firstSrc, 0, nil) else {
    fputs("Failed to decode first PNG frame\n", stderr)
    exit(1)
}

let width = firstImg.width
let height = firstImg.height

try? fm.removeItem(at: outputURL)
let writer = try AVAssetWriter(outputURL: outputURL, fileType: .mp4)
let videoSettings: [String: Any] = [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: width,
    AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [
        AVVideoAverageBitRateKey: 4_000_000,
        AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
        AVVideoMaxKeyFrameIntervalKey: Int(fps)
    ]
]
let input = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings)
input.expectsMediaDataInRealTime = false

let adaptor = AVAssetWriterInputPixelBufferAdaptor(
    assetWriterInput: input,
    sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: Int(kCVPixelFormatType_32BGRA),
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height
    ]
)

writer.add(input)
guard writer.startWriting() else {
    fputs("AVAssetWriter failed to start: \(String(describing: writer.error))\n", stderr)
    exit(1)
}
writer.startSession(atSourceTime: .zero)

guard let pool = adaptor.pixelBufferPool else {
    fputs("PixelBufferPool unavailable: \(String(describing: writer.error))\n", stderr)
    exit(1)
}

let colorSpace = CGColorSpaceCreateDeviceRGB()
let bitmapInfo = CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue

for (idx, fileURL) in files.enumerated() {
    while !input.isReadyForMoreMediaData {
        Thread.sleep(forTimeInterval: 0.005)
    }
    guard let src = CGImageSourceCreateWithURL(fileURL as CFURL, nil),
          let cgImg = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        fputs("Failed to read frame \(fileURL.lastPathComponent)\n", stderr)
        exit(1)
    }
    var pbOpt: CVPixelBuffer?
    let status = CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pbOpt)
    guard status == kCVReturnSuccess, let pb = pbOpt else {
        fputs("Failed to allocate pixel buffer at frame \(idx)\n", stderr)
        exit(1)
    }
    CVPixelBufferLockBaseAddress(pb, [])
    if let base = CVPixelBufferGetBaseAddress(pb),
       let ctx = CGContext(
           data: base,
           width: width,
           height: height,
           bitsPerComponent: 8,
           bytesPerRow: CVPixelBufferGetBytesPerRow(pb),
           space: colorSpace,
           bitmapInfo: bitmapInfo
       ) {
        ctx.draw(cgImg, in: CGRect(x: 0, y: 0, width: width, height: height))
    }
    CVPixelBufferUnlockBaseAddress(pb, [])
    let pts = CMTime(value: Int64(idx), timescale: fps)
    if !adaptor.append(pb, withPresentationTime: pts) {
        fputs("Failed appending frame \(idx): \(String(describing: writer.error))\n", stderr)
        exit(1)
    }
}

input.markAsFinished()
let sem = DispatchSemaphore(value: 0)
writer.finishWriting { sem.signal() }
sem.wait()

guard writer.status == .completed else {
    fputs("Encoding did not complete: status=\(writer.status.rawValue) err=\(String(describing: writer.error))\n", stderr)
    exit(1)
}

let bytes = (try? fm.attributesOfItem(atPath: outputURL.path)[.size] as? Int) ?? 0
print("ENCODED OK: \(outputURL.lastPathComponent) (\(files.count) frames, \(width)x\(height) @ \(fps)fps, \(bytes) bytes)")
