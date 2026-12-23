package megabytesme.minelights.mixin;

import megabytesme.minelights.network.MineLightsCommands;
import net.minecraft.client.multiplayer.ClientCommonPacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ClientCommonPacketListenerImpl.class)
public class ClientCommonPacketListenerMixin {
    @Inject(method = "handleCommands", at = @At("TAIL"), require = 0)
    private void minelights$registerCommandSuggestions(CallbackInfo ci) {
        MineLightsCommands.registerClientCommandSuggestions(this);
    }
}
