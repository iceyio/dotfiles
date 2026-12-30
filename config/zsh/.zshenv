typeset -U path
export ANDROID_SDK_ROOT=/opt/android-sdk
export ANDROID_AVD_HOME=~/.config/.android/avd
path=(~/.local/bin $path ~/Projects/Scripts ~/.spicetify
	$ANDROID_SDK_ROOT/{cmdline-tools/bin,platform-tools,build-tools/35.0.1,emulator})

export EDITOR=nvim
export _JAVA_AWT_WM_NONREPARENTING=1
