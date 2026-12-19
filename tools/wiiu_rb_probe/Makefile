#-------------------------------------------------------------------------------
# rb_probe Aroma plugin (rb_probe.wps): docs/rollback-console.md, P0.
#
# The same toolchain as Sm4shCloneTool's plugin (tools/sm4shclonetool/aroma/Makefile, which explains the choice: every
# Aroma plugin loader since May 2024 accepts a WUPS 0.8.1 plugin built with the May 2024 wut), from the wiiu-env images:
#   ghcr.io/wiiu-env/devkitppc:20240505            (devkitPPC 45.2 + wut, under /opt/devkitpro)
#   ghcr.io/wiiu-env/wiiupluginsystem:20240505     (WUPS 0.8.1: /artifacts -> $(DEVKITPRO))
#   ghcr.io/wiiu-env/libmappedmemory:20230621      (Aroma's memory mapping module's API: /artifacts -> $(DEVKITPRO))
# No FunctionPatcher and no kernel library: the plugin writes no code of the game (it replaces only system library functions
# for the game: VPADRead, and since v0.2 OSWaitEvent, OSWaitEventWithTimeout, GX2WaitForVsync and GX2WaitForFlip).
# Then:  make        (rb_probe.wps)
#-------------------------------------------------------------------------------
.SUFFIXES:

ifeq ($(strip $(DEVKITPRO)),)
$(error "Please set DEVKITPRO in your environment. export DEVKITPRO=<path to>/devkitpro")
endif

TOPDIR ?= $(CURDIR)

include $(DEVKITPRO)/wups/share/wups_rules

WUT_ROOT	:=	$(DEVKITPRO)/wut
WUMS_ROOT	:=	$(DEVKITPRO)/wums

TARGET		:=	rb_probe
BUILD		:=	build
SOURCES		:=	src
DATA		:=
INCLUDES	:=	src
export SOURCE_DATE_EPOCH	?=	1714867200

CFLAGS	:=	-g -Wall -Wextra -Wno-unused-parameter -O2 -ffunction-sections $(MACHDEP)
CFLAGS	+=	$(INCLUDE) -D__WIIU__ -D__WUT__ -D__WUPS__
CXXFLAGS	:=	$(CFLAGS)
ASFLAGS	:=	-g $(ARCH)
LDFLAGS	=	-g $(ARCH) $(RPXSPECS) -Wl,-Map,$(notdir $*.map) -T$(WUMS_ROOT)/share/libmappedmemory.ld $(WUPSSPECS)

LIBS	:=	-lmappedmemory -lwups -lwut
LIBDIRS	:=	$(PORTLIBS) $(WUMS_ROOT) $(WUPS_ROOT) $(WUT_ROOT)

ifneq ($(BUILD),$(notdir $(CURDIR)))

export OUTPUT	:=	$(CURDIR)/$(TARGET)
export TOPDIR	:=	$(CURDIR)
export VPATH	:=	$(foreach dir,$(SOURCES),$(CURDIR)/$(dir))
export DEPSDIR	:=	$(CURDIR)/$(BUILD)

CFILES		:=	$(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.c)))
export LD	:=	$(CC)
export OFILES	:=	$(CFILES:.c=.o)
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
