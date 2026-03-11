"""Module type schema for Android.bp — property definitions and documentation.

Extracted from AOSP build/soong/ source. Covers the most common module types.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PropDef:
    name: str
    type: str  # "string", "bool", "list[string]", "int", "map"
    doc: str = ""
    required: bool = False


@dataclass
class ModuleDef:
    name: str
    doc: str = ""
    properties: list[PropDef] = field(default_factory=list)


# --- Common property sets ---

_COMMON_PROPS: list[PropDef] = [
    PropDef("name", "string", "Unique module name", required=True),
    PropDef("defaults", "list[string]", "Modules providing default values"),
    PropDef("visibility", "list[string]", "Visibility rules (e.g., ['//visibility:public'])"),
    PropDef("enabled", "bool", "Whether this module is enabled"),
    PropDef("host_supported", "bool", "Whether this module can be built for the host"),
    PropDef("device_supported", "bool", "Whether this module can be built for the device"),
    PropDef("owner", "string", "Module owner for licensing"),
    PropDef("vendor", "bool", "Install to vendor partition"),
    PropDef("proprietary", "bool", "Alias for vendor: true"),
    PropDef("product_specific", "bool", "Install to product partition"),
    PropDef("system_ext_specific", "bool", "Install to system_ext partition"),
    PropDef("apex_available", "list[string]", "APEXes this module is available to"),
    PropDef("min_sdk_version", "string", "Minimum SDK version"),
    PropDef("required", "list[string]", "Modules required at runtime"),
    PropDef("compile_multilib", "string", "Build for which architectures (both, 32, 64, first)"),
    PropDef("target", "map", "Target-specific properties (android, host, linux_glibc, etc.)"),
    PropDef("arch", "map", "Architecture-specific properties (arm, arm64, x86, x86_64)"),
]

_CC_PROPS: list[PropDef] = [
    PropDef("srcs", "list[string]", "Source files (.c, .cpp, .cc, .S)"),
    PropDef("exclude_srcs", "list[string]", "Source files to exclude"),
    PropDef("generated_sources", "list[string]", "Generated source modules"),
    PropDef("generated_headers", "list[string]", "Generated header modules"),
    PropDef("shared_libs", "list[string]", "Shared library dependencies"),
    PropDef("static_libs", "list[string]", "Static library dependencies"),
    PropDef("whole_static_libs", "list[string]", "Static libs linked as whole archives"),
    PropDef("header_libs", "list[string]", "Header-only library dependencies"),
    PropDef("export_shared_lib_headers", "list[string]", "Re-export headers from shared libs"),
    PropDef("export_static_lib_headers", "list[string]", "Re-export headers from static libs"),
    PropDef("export_header_lib_headers", "list[string]", "Re-export headers from header libs"),
    PropDef("cflags", "list[string]", "C/C++ compiler flags"),
    PropDef("cppflags", "list[string]", "C++ compiler flags"),
    PropDef("conlyflags", "list[string]", "C-only compiler flags"),
    PropDef("asflags", "list[string]", "Assembly compiler flags"),
    PropDef("ldflags", "list[string]", "Linker flags"),
    PropDef("local_include_dirs", "list[string]", "Local include directories"),
    PropDef("export_include_dirs", "list[string]", "Include dirs exported to dependents"),
    PropDef("include_dirs", "list[string]", "Global include directories (deprecated)"),
    PropDef("stl", "string", "C++ STL to use (libc++, libc++_static, none)"),
    PropDef("rtti", "bool", "Enable C++ RTTI"),
    PropDef("cpp_std", "string", "C++ standard version"),
    PropDef("c_std", "string", "C standard version"),
    PropDef("sanitize", "map", "Sanitizer options (address, cfi, integer_overflow, etc.)"),
    PropDef("strip", "map", "Strip options (none, keep_symbols)"),
    PropDef("recovery_available", "bool", "Available on recovery partition"),
    PropDef("vendor_available", "bool", "Available to vendor modules"),
    PropDef("product_available", "bool", "Available to product modules"),
    PropDef("vndk", "map", "VNDK properties"),
    PropDef("double_loadable", "bool", "Can be loaded in multiple processes"),
    PropDef("stem", "string", "Output file name stem"),
    PropDef("suffix", "string", "Output file name suffix"),
    PropDef("relative_install_path", "string", "Relative install path under default location"),
    PropDef("install_in_data", "bool", "Install to /data"),
    PropDef("sdk_version", "string", "SDK version for NDK modules"),
    PropDef("nocrt", "bool", "Do not link C runtime"),
    PropDef("system_shared_libs", "list[string]", "System shared libraries to use"),
]

_JAVA_PROPS: list[PropDef] = [
    PropDef("srcs", "list[string]", "Source files (.java, .kt)"),
    PropDef("exclude_srcs", "list[string]", "Source files to exclude"),
    PropDef("static_libs", "list[string]", "Static library dependencies"),
    PropDef("libs", "list[string]", "Library dependencies (not linked)"),
    PropDef("sdk_version", "string", "SDK version (current, core_current, system_current, etc.)"),
    PropDef("java_version", "string", "Java language version"),
    PropDef("javacflags", "list[string]", "Additional javac flags"),
    PropDef("errorprone", "map", "Error Prone checker config"),
    PropDef("hostdex", "bool", "Build for host dex"),
    PropDef("installable", "bool", "Whether module is installable"),
    PropDef("jarjar_rules", "string", "JarJar rules file"),
    PropDef("resource_dirs", "list[string]", "Java resource directories"),
    PropDef("manifest", "string", "Path to AndroidManifest.xml"),
    PropDef("kotlincflags", "list[string]", "Kotlin compiler flags"),
    PropDef("common_srcs", "list[string]", "Common source files for multiplatform"),
    PropDef("plugins", "list[string]", "Annotation processor modules"),
    PropDef("optimize", "map", "Optimization options (enabled, shrink, obfuscate, proguard_flags_files)"),
]

_ANDROID_APP_PROPS: list[PropDef] = [
    PropDef("certificate", "string", "Signing certificate (platform, shared, media, testkey)"),
    PropDef("overrides", "list[string]", "Modules this overrides"),
    PropDef("package_name", "string", "Override application package name"),
    PropDef("privileged", "bool", "Whether this is a privileged app"),
    PropDef("platform_apis", "bool", "Use platform (hidden) APIs"),
    PropDef("use_embedded_native_libs", "bool", "Use native libs from APK directly"),
    PropDef("jni_libs", "list[string]", "JNI native library dependencies"),
    PropDef("resource_dirs", "list[string]", "Android resource directories"),
    PropDef("asset_dirs", "list[string]", "Android asset directories"),
    PropDef("aaptflags", "list[string]", "Additional AAPT flags"),
    PropDef("additional_manifests", "list[string]", "Additional manifest files to merge"),
    PropDef("dex_preopt", "map", "Dex preopt configuration"),
]

_GENRULE_PROPS: list[PropDef] = [
    PropDef("srcs", "list[string]", "Input files"),
    PropDef("out", "list[string]", "Output file names"),
    PropDef("tools", "list[string]", "Tool modules (referenced via $(location))"),
    PropDef("tool_files", "list[string]", "Tool files (referenced via $(location))"),
    PropDef("cmd", "string", "Command to execute. Use $(location), $(in), $(out), $(genDir)"),
    PropDef("export_include_dirs", "list[string]", "Generated include directories"),
]

_PREBUILT_PROPS: list[PropDef] = [
    PropDef("src", "string", "Prebuilt source file"),
    PropDef("filename", "string", "Output filename (default: module name)"),
    PropDef("sub_dir", "string", "Subdirectory under install path"),
    PropDef("filename_from_src", "bool", "Use source filename"),
    PropDef("installable", "bool", "Whether module is installable"),
]

_PACKAGE_PROPS: list[PropDef] = [
    PropDef("default_applicable_licenses", "list[string]", "Default licenses for this package"),
    PropDef("default_visibility", "list[string]", "Default visibility for modules in this package"),
]

_LICENSE_PROPS: list[PropDef] = [
    PropDef("name", "string", "License name", required=True),
    PropDef("visibility", "list[string]", "Visibility rules"),
    PropDef("license_kinds", "list[string]", "SPDX license identifiers"),
    PropDef("license_text", "list[string]", "License text files"),
]

_FILEGROUP_PROPS: list[PropDef] = [
    PropDef("name", "string", "Module name", required=True),
    PropDef("srcs", "list[string]", "Source files in the group"),
    PropDef("exclude_srcs", "list[string]", "Files to exclude"),
    PropDef("path", "string", "Path prefix to strip from srcs"),
]

_HIDL_PROPS: list[PropDef] = [
    PropDef("name", "string", "Module name", required=True),
    PropDef("root", "string", "HIDL root package"),
    PropDef("srcs", "list[string]", "HIDL source files (.hal)"),
    PropDef("interfaces", "list[string]", "Interface dependencies"),
    PropDef("types", "list[string]", "Type dependencies"),
    PropDef("gen_java", "bool", "Generate Java bindings"),
    PropDef("gen_java_constants", "bool", "Generate Java constants"),
]

_AIDL_PROPS: list[PropDef] = [
    PropDef("name", "string", "Module name", required=True),
    PropDef("srcs", "list[string]", "AIDL source files"),
    PropDef("local_include_dir", "string", "Local include directory for imports"),
    PropDef("stability", "string", "Interface stability (vintf)"),
    PropDef("backend", "map", "Backend-specific config (java, cpp, ndk, rust)"),
    PropDef("imports", "list[string]", "AIDL module dependencies"),
    PropDef("versions_with_info", "list[map]", "Version history with imports"),
    PropDef("frozen", "bool", "Whether the interface is frozen"),
]

_RUST_PROPS: list[PropDef] = [
    PropDef("srcs", "list[string]", "Rust source files (.rs)"),
    PropDef("crate_name", "string", "Rust crate name"),
    PropDef("edition", "string", "Rust edition (2015, 2018, 2021)"),
    PropDef("rustlibs", "list[string]", "Rust library dependencies"),
    PropDef("rlibs", "list[string]", "Rust rlib dependencies"),
    PropDef("dylibs", "list[string]", "Rust dylib dependencies"),
    PropDef("proc_macros", "list[string]", "Proc macro dependencies"),
    PropDef("features", "list[string]", "Enabled Cargo features"),
    PropDef("flags", "list[string]", "Additional rustc flags"),
    PropDef("shared_libs", "list[string]", "C/C++ shared lib dependencies"),
    PropDef("static_libs", "list[string]", "C/C++ static lib dependencies"),
]


def _merge(*prop_lists: list[PropDef]) -> list[PropDef]:
    """Merge property lists, later entries override earlier ones."""
    seen: dict[str, PropDef] = {}
    for plist in prop_lists:
        for p in plist:
            seen[p.name] = p
    return list(seen.values())


# --- Module definitions ---

MODULE_TYPES: dict[str, ModuleDef] = {}


def _reg(name: str, doc: str, *extra_props: list[PropDef]):
    MODULE_TYPES[name] = ModuleDef(
        name=name, doc=doc, properties=_merge(_COMMON_PROPS, *extra_props)
    )


# Package & license
MODULE_TYPES["package"] = ModuleDef("package", "Package-level metadata and license defaults", _PACKAGE_PROPS)
MODULE_TYPES["license"] = ModuleDef("license", "License definition", _LICENSE_PROPS)
MODULE_TYPES["license_kind"] = ModuleDef("license_kind", "License kind definition", [
    PropDef("name", "string", "License kind name", required=True),
    PropDef("visibility", "list[string]", "Visibility rules"),
    PropDef("conditions", "list[string]", "License conditions"),
    PropDef("url", "string", "URL for license information"),
])

# CC modules
_reg("cc_library", "C/C++ shared + static library", _CC_PROPS)
_reg("cc_library_shared", "C/C++ shared library (.so)", _CC_PROPS)
_reg("cc_library_static", "C/C++ static library (.a)", _CC_PROPS)
_reg("cc_library_headers", "C/C++ header-only library", _CC_PROPS)
_reg("cc_binary", "C/C++ executable binary", _CC_PROPS)
_reg("cc_binary_host", "C/C++ host executable", _CC_PROPS)
_reg("cc_test", "C/C++ test binary (uses gtest)", _CC_PROPS, [
    PropDef("gtest", "bool", "Whether this test uses gtest (default: true)"),
    PropDef("test_suites", "list[string]", "Test suites (general-tests, device-tests)"),
    PropDef("auto_gen_config", "bool", "Auto-generate test config"),
    PropDef("data", "list[string]", "Test data files"),
])
_reg("cc_test_library", "C/C++ test library", _CC_PROPS)
_reg("cc_test_host", "C/C++ host test binary", _CC_PROPS)
_reg("cc_defaults", "Default values for cc_* modules", _CC_PROPS)
_reg("cc_fuzz", "C/C++ fuzz test", _CC_PROPS, [
    PropDef("corpus", "list[string]", "Fuzz corpus files"),
    PropDef("dictionary", "string", "Fuzz dictionary file"),
])
_reg("cc_prebuilt_library_shared", "Prebuilt shared library", _CC_PROPS, _PREBUILT_PROPS)
_reg("cc_prebuilt_library_static", "Prebuilt static library", _CC_PROPS, _PREBUILT_PROPS)
_reg("cc_prebuilt_binary", "Prebuilt binary", _CC_PROPS, _PREBUILT_PROPS)

# Java modules
_reg("java_library", "Java library", _JAVA_PROPS)
_reg("java_library_static", "Java static library", _JAVA_PROPS)
_reg("java_library_host", "Java host library", _JAVA_PROPS)
_reg("java_test", "Java test", _JAVA_PROPS, [
    PropDef("test_suites", "list[string]", "Test suites"),
    PropDef("auto_gen_config", "bool", "Auto-generate test config"),
])
_reg("java_test_host", "Java host test", _JAVA_PROPS)
_reg("java_defaults", "Default values for java_* modules", _JAVA_PROPS)
_reg("java_import", "Prebuilt Java library (.jar)", [
    PropDef("jars", "list[string]", "Prebuilt jar files"),
])
_reg("java_binary", "Java executable", _JAVA_PROPS)
_reg("java_binary_host", "Java host executable", _JAVA_PROPS)

# Android modules
_reg("android_app", "Android application (APK)", _JAVA_PROPS, _ANDROID_APP_PROPS)
_reg("android_test", "Android instrumentation test", _JAVA_PROPS, _ANDROID_APP_PROPS, [
    PropDef("test_suites", "list[string]", "Test suites"),
    PropDef("instrumentation_for", "string", "Package this test instruments"),
])
_reg("android_test_helper_app", "Helper app for android_test", _JAVA_PROPS, _ANDROID_APP_PROPS)
_reg("android_library", "Android library (AAR)", _JAVA_PROPS, _ANDROID_APP_PROPS)
_reg("android_library_import", "Prebuilt Android library", [
    PropDef("aars", "list[string]", "Prebuilt AAR files"),
])
_reg("android_app_certificate", "App signing certificate", [
    PropDef("certificate", "string", "Certificate name (without extension)"),
])
_reg("override_android_app", "Override an android_app module", _ANDROID_APP_PROPS)

# Build tools
_reg("genrule", "Generic build rule (runs a command)", _GENRULE_PROPS)
_reg("gensrcs", "Generate one output per input source", _GENRULE_PROPS, [
    PropDef("output_extension", "string", "Output file extension"),
])
MODULE_TYPES["filegroup"] = ModuleDef("filegroup", "Group of files for referencing", _FILEGROUP_PROPS)

# Prebuilt
_reg("prebuilt_etc", "Prebuilt file installed to /system/etc", _PREBUILT_PROPS)
_reg("prebuilt_etc_host", "Prebuilt file for host", _PREBUILT_PROPS)
_reg("prebuilt_font", "Prebuilt font file", _PREBUILT_PROPS)
_reg("prebuilt_firmware", "Prebuilt firmware file", _PREBUILT_PROPS)
_reg("prebuilt_usr_share", "Prebuilt file installed to /system/usr/share", _PREBUILT_PROPS)

# VNDK
_reg("vndk_prebuilt_shared", "Prebuilt VNDK shared library", _CC_PROPS, _PREBUILT_PROPS)

# HIDL & AIDL
MODULE_TYPES["hidl_interface"] = ModuleDef("hidl_interface", "HIDL interface definition", _HIDL_PROPS)
MODULE_TYPES["aidl_interface"] = ModuleDef("aidl_interface", "AIDL interface definition", _AIDL_PROPS)

# Rust
_reg("rust_library", "Rust library (rlib)", _RUST_PROPS)
_reg("rust_binary", "Rust executable", _RUST_PROPS)
_reg("rust_test", "Rust test", _RUST_PROPS)
_reg("rust_ffi", "Rust FFI library", _RUST_PROPS)
_reg("rust_proc_macro", "Rust proc macro", _RUST_PROPS)
_reg("rust_defaults", "Defaults for rust_* modules", _RUST_PROPS)

# Python
_reg("python_binary_host", "Python host binary", [
    PropDef("srcs", "list[string]", "Python source files"),
    PropDef("main", "string", "Main Python file"),
    PropDef("libs", "list[string]", "Python library dependencies"),
    PropDef("version", "map", "Python version constraints"),
])
_reg("python_library_host", "Python host library", [
    PropDef("srcs", "list[string]", "Python source files"),
    PropDef("pkg_path", "string", "Package path for imports"),
])
_reg("python_test_host", "Python host test", [
    PropDef("srcs", "list[string]", "Python source files"),
    PropDef("main", "string", "Main Python file"),
    PropDef("test_suites", "list[string]", "Test suites"),
])

# Sysprop
_reg("sysprop_library", "System property library", [
    PropDef("srcs", "list[string]", "Sysprop files (.sysprop)"),
    PropDef("property_owner", "string", "Property owner (Platform, Vendor, Odm)"),
])

# APEX
_reg("apex", "APEX module", [
    PropDef("manifest", "string", "APEX manifest file"),
    PropDef("androidManifest", "string", "Android manifest file"),
    PropDef("native_shared_libs", "list[string]", "Native shared libraries in APEX"),
    PropDef("binaries", "list[string]", "Binaries in APEX"),
    PropDef("java_libs", "list[string]", "Java libraries in APEX"),
    PropDef("prebuilts", "list[string]", "Prebuilt files in APEX"),
    PropDef("key", "string", "APEX signing key"),
    PropDef("certificate", "string", "APEX certificate"),
    PropDef("updatable", "bool", "Whether APEX is updatable"),
    PropDef("compressible", "bool", "Whether APEX can be compressed"),
])
_reg("apex_key", "APEX signing key", [
    PropDef("public_key", "string", "Public key file"),
    PropDef("private_key", "string", "Private key file"),
])

# Phony
_reg("phony", "Phony target (no build output)", [
    PropDef("name", "string", "Target name", required=True),
])


def get_module_def(module_type: str) -> ModuleDef | None:
    return MODULE_TYPES.get(module_type)


def get_all_module_types() -> list[str]:
    return sorted(MODULE_TYPES.keys())


def get_properties_for(module_type: str) -> list[PropDef]:
    mod = MODULE_TYPES.get(module_type)
    return mod.properties if mod else []
