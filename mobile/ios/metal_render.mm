#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "metal_render.hpp"
#include "ose_graphics.hpp"

namespace ose::graphics {
MetalRenderResult render_metal_fixture(std::uint32_t width, std::uint32_t height) noexcept {
    using R = MetalRenderResult;
    if (!rgba8_bytes(width, height) || width > 2048 || height > 2048) return R::InvalidSize;
    @autoreleasepool {
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (!device) return R::NoDevice;
        id<MTLCommandQueue> queue = [device newCommandQueue];
        if (!queue) return R::AllocationFailed;
        // Original OSE fixture shaders, not a translation of X-Ray shaders.
        NSString* source = @"#include <metal_stdlib>\n"
          @"using namespace metal;\n"
          @"struct V { packed_float3 p; packed_float3 n; packed_float2 uv; };\n"
          @"struct O { float4 p [[position]]; float3 n; };\n"
          @"vertex O vmain(const device V* v [[buffer(0)]], uint i [[vertex_id]]) { O o; o.p=float4(float3(v[i].p),1); o.n=float3(v[i].n); return o; }\n"
          @"fragment float4 fmain(O in [[stage_in]]) { float d=max(dot(normalize(in.n),normalize(float3(0.2,0.5,1.0))),0.0); return float4(float3(0.25,0.5,0.7)*(0.2+0.8*d),1); }\n";
        NSError* error = nil;
        id<MTLLibrary> library = [device newLibraryWithSource:source options:nil error:&error];
        if (!library) return R::ShaderFailed;
        MTLRenderPipelineDescriptor* pipelineDesc = [MTLRenderPipelineDescriptor new];
        pipelineDesc.vertexFunction = [library newFunctionWithName:@"vmain"];
        pipelineDesc.fragmentFunction = [library newFunctionWithName:@"fmain"];
        if (!pipelineDesc.vertexFunction || !pipelineDesc.fragmentFunction) return R::ShaderFailed;
        pipelineDesc.colorAttachments[0].pixelFormat = MTLPixelFormatRGBA8Unorm;
        pipelineDesc.depthAttachmentPixelFormat = MTLPixelFormatDepth32Float;
        id<MTLRenderPipelineState> pipeline = [device newRenderPipelineStateWithDescriptor:pipelineDesc error:&error];
        if (!pipeline) return R::ShaderFailed;
        MTLDepthStencilDescriptor* depthDesc = [MTLDepthStencilDescriptor new];
        depthDesc.depthCompareFunction = MTLCompareFunctionLess;
        depthDesc.depthWriteEnabled = YES;
        id<MTLDepthStencilState> depthState = [device newDepthStencilStateWithDescriptor:depthDesc];
        MTLTextureDescriptor* colorDesc = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:width height:height mipmapped:NO];
        colorDesc.usage = MTLTextureUsageRenderTarget;
        colorDesc.storageMode = MTLStorageModePrivate;
        MTLTextureDescriptor* depthTexDesc = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatDepth32Float width:width height:height mipmapped:NO];
        depthTexDesc.usage = MTLTextureUsageRenderTarget;
        depthTexDesc.storageMode = MTLStorageModePrivate;
        id<MTLTexture> color = [device newTextureWithDescriptor:colorDesc];
        id<MTLTexture> depth = [device newTextureWithDescriptor:depthTexDesc];
        const Vertex vertices[] = {
            {{-0.8f,-0.8f,0.5f},{0,0,1},{0,0}},
            {{0.8f,-0.8f,0.5f},{0,0,1},{1,0}},
            {{0,0.8f,0.5f},{0,0,1},{0.5f,1}}
        };
        id<MTLBuffer> buffer = [device newBufferWithBytes:vertices length:sizeof(vertices) options:MTLResourceStorageModeShared];
        if (!depthState || !color || !depth || !buffer) return R::AllocationFailed;
        MTLRenderPassDescriptor* pass = [MTLRenderPassDescriptor renderPassDescriptor];
        pass.colorAttachments[0].texture = color;
        pass.colorAttachments[0].loadAction = MTLLoadActionClear;
        pass.colorAttachments[0].storeAction = MTLStoreActionStore;
        pass.colorAttachments[0].clearColor = MTLClearColorMake(0,0,0,1);
        pass.depthAttachment.texture = depth;
        pass.depthAttachment.loadAction = MTLLoadActionClear;
        pass.depthAttachment.storeAction = MTLStoreActionDontCare;
        pass.depthAttachment.clearDepth = 1.0;
        id<MTLCommandBuffer> commands = [queue commandBuffer];
        if (!commands) return R::EncodingFailed;
        id<MTLRenderCommandEncoder> encoder = [commands renderCommandEncoderWithDescriptor:pass];
        if (!encoder) return R::EncodingFailed;
        [encoder setRenderPipelineState:pipeline];
        [encoder setDepthStencilState:depthState];
        [encoder setVertexBuffer:buffer offset:0 atIndex:0];
        [encoder drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [encoder endEncoding];
        [commands commit];
        [commands waitUntilCompleted];
        return commands.status == MTLCommandBufferStatusCompleted ? R::Success : R::ExecutionFailed;
    }
}
}
