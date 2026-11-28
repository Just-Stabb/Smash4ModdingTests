#-------------------------------------------------------------------------------
# Sm4shCloneTool Aroma plugin (sm4shclonetool.wps)
#
# Needs devkitPPC, wut, the Wii U plugin system (WUPS) 0.8.1 and Aroma's libkernel / libnotifications, as shipped:
#   ghcr.io/wiiu-env/devkitppc:20240505            (devkitPPC 45.2 + wut, under /opt/devkitpro)
#   ghcr.io/wiiu-env/wiiupluginsystem:20240505     (WUPS 0.8.1)  -> $(DEVKITPRO)/wups
#   ghcr.io/wiiu-env/libkernel:20230621            -> $(DEVKITPRO)/wums
#   ghcr.io/wiiu-env/libnotifications:20240426     -> $(DEVKITPRO)/wums
# Build against WUPS 0.8.1, not a newer one: the plugin's meta then says wups=0.8.1, which every Aroma plugin loader
# since May 2024 accepts (a 0.9.x plugin is refused, "Incompatible version", by every loader older than its WUPS).
# The build date is the toolchain's (SOURCE_DATE_EPOCH, GCC's __DATE__ / __TIME__, which WUPS writes as the meta's
# buildtimestamp): Aroma's plugin loader since v0.4.0 (2026-04) disables, as possibly having newlib's "reent bug", any
# plugin of WUPS 0.7.1 - 0.9.0 whose buildtimestamp is on or after Jan 25 2026, the sign of a newer wut it was built
# with. This one is built with the May 2024 wut / WUPS 0.8.1, so its timestamp says May 2024 (tests/plugin_wps_test.py
# checks it).
# Then:  make            (make CAVE_KB=1024 for a bigger code cave; the default 512 KB fits about 50 fighter clones;
#                         the cave is in the plugin's .bss, so it costs Aroma's plugin heap, not the file)
#-------------------------------------------------------------------------------
.SUFFIXES:

ifeq ($(strip $(DEVKITPRO)),)
$(error "Please set DEVKITPRO in your environment. export DEVKITPRO=<path to>/devkitpro")
endif

TOPDIR ?= $(CURDIR)

include $(DEVKITPRO)/wups/share/wups_rules

WUT_ROOT	:=	$(DEVKITPRO)/wut
WUMS_ROOT	:=	$(DEVKITPRO)/wums

TARGET		:=	sm4shclonetool
BUILD		:=	build
SOURCES		:=	src
DATA		:=
INCLUDES	:=	src
export SOURCE_DATE_EPOCH	?=	1714867200
CAVE_KB		?=	512
# the plugin's version (its meta's version=) is the tool's
S4CT_VERSION	:=	$(shell sed -n 's/^VERSION = "\(.*\)"/\1/p' $(TOPDIR)/../sm4shclonetool/__init__.py)
ifeq ($(strip $(S4CT_VERSION)),)
$(error "no VERSION in ../sm4shclonetool/__init__.py")
endif

CFLAGS	:=	-g -Wall -O2 -ffunction-sections $(MACHDEP) -DCAVE_KB=$(CAVE_KB) -DS4CT_VERSION=\"$(S4CT_VERSION)\"
CFLAGS	+=	$(INCLUDE) -D__WIIU__ -D__WUT__ -D__WUPS__
CXXFLAGS	:=	$(CFLAGS)
ASFLAGS	:=	-g $(ARCH)
LDFLAGS	=	-g $(ARCH) $(RPXSPECS) -Wl,-Map,$(notdir $*.map) -T$(WUMS_ROOT)/share/libkernel.ld $(WUPSSPECS)

LIBS	:=	-lnotifications -lkernel -lwups -lwut
LIBDIRS	:=	$(PORTLIBS) $(WUMS_ROOT) $(WUPS_ROOT) $(WUT_ROOT)

ifneq ($(BUILD),$(notdir $(CURDIR)))

export OUTPUT	:=	$(CURDIR)/$(TARGET)
export TOPDIR	:=	$(CURDIR)
export VPATH	:=	$(foreach dir,$(SOURCES),$(CURDIR)/$(dir))
export DEPSDIR	:=	$(CURDIR)/$(BUILD)

CFILES		:=	$(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.c)))
SFILES		:=	$(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.S)))
# libnotifications is C++ (std::map): link with the C++ driver, for libstdc++
export LD	:=	$(CXX)
export OFILES	:=	$(CFILES:.c=.o) $(SFILES:.S=.o)
export INCLUDE	:=	$(foreach dir,$(INCLUDES),-I$(CURDIR)/$(dir)) \
			$(foreach dir,$(LIBDIRS),-I$(dir)/include) -I$(CURDIR)/$(BUILD)
export LIBPATHS	:=	$(foreach dir,$(LIBDIRS),-L$(dir)/lib)

.PHONY: $(BUILD) clean all

all: $(BUILD)

$(BUILD):
	@[ -d $@ ] || mkdir -p $@
	@$(MAKE) --no-print-directory -C $(BUILD) -f $(CURDIR)/Makefile

clean:
	@echo clean ...
	@rm -fr $(BUILD) $(TARGET).wps $(TARGET).elf

else
.PHONY: all

DEPENDS	:=	$(OFILES:.o=.d)

all: $(OUTPUT).wps

$(OUTPUT).wps: $(OUTPUT).elf
$(OUTPUT).elf: $(OFILES)

-include $(DEPENDS)

endif
