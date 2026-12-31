// The generator places the model imports with the shared equipment class.
class HarborGauge extends Actor;

// Insert material and model imports here.

event PostBeginPlay()
{
    Super.PostBeginPlay();
    PlayAnimationOnChannelInstantEaseIn(0, 'Pressure', kCAIF_EndBehaviorLoop);
}

defaultproperties
{
    DrawType=DT_Mesh
    Mesh=SkeletalMesh'HarborWorks.HarborWatchRig.Body'
    bInGameRenderable=True
    bGameRelevant=True
    bUnlit=True
    ShouldSerializeSkeletonInstance=True
}
