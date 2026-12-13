#pragma once
#include <cstdint>
namespace ose::graphics {
enum class MetalRenderResult { Success, InvalidSize, NoDevice, AllocationFailed, ShaderFailed, EncodingFailed, ExecutionFailed };
// Synchronous, offscreen validation only. No drawable or game scene integration.
MetalRenderResult render_metal_fixture(std::uint32_t width, std::uint32_t height) noexcept;
}
