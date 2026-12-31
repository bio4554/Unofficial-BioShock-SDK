// Place the actor origin 30 units above a flat floor. Send a Trigger event to tip
// the beacon and a second event to return it to service.
class HarborBeacon extends Actor
    placeable
    dependson(HarborGauge);

var HarborGauge Gauge;
var bool bTipped;
var Vector BasePosition;
var Rotator BaseFacing;

event int GetDesiredAnimationCapabilities()
{
    return Super.GetDesiredAnimationCapabilities() | kDAC_Ragdoll;
}

event PostBeginPlay()
{
    Super.PostBeginPlay();
    BasePosition = Location;
    BaseFacing = Rotation;
    PlayAnimationOnChannelInstantEaseIn(0, 'Signal', kCAIF_EndBehaviorLoop);
    ForcePoseUpdate();
    Gauge = Spawn(class'HarborGauge', self);
    if (Gauge != None)
        AttachToBone(Gauge, 'Watch');
}

event Trigger(Actor Other, Pawn EventInstigator)
{
    local Ragdoll Rig;
    Rig = GetRagdoll();
    if (Rig == None)
        return;
    Rig.SetRisePoseMatchingEnabled(false);
    if (bTipped)
    {
        Rig.SetMotorsEnabled(true, 0.5);
        Rig.Rise(true);
        SetLocation(BasePosition);
        SetRotation(BaseFacing);
    }
    else
    {
        Rig.SetMotorsEnabled(false, 0);
        Rig.Fall(false);
        HavokActivate(true);
        HavokSetLinearVelocityAll(vect(0,55,-110));
    }
    bTipped = !bTipped;
}

event Destroyed()
{
    if (Gauge != None)
        Gauge.Destroy();
    Super.Destroyed();
}

defaultproperties
{
    DrawType=DT_Mesh
    Mesh=SkeletalMesh'HarborWorks.HarborBeaconRig.Body'
    bGameRelevant=True
    bInGameRenderable=True
    bCollideActors=True
    bBlockActors=True
    bProjTarget=True
    bUnlit=True
    CollisionRadius=18
    CollisionHeight=28
    ShouldSerializeSkeletonInstance=True
}
