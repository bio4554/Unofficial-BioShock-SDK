// Place one bell in your level. Connect its Event to a repeatable effect.
class HarborBell extends Actor placeable;

var transient int RingsLeft;

event PostBeginPlay()
{
    local HarborOptions Options;

    Super.PostBeginPlay();
    Options = new(, "Harbor_Bell") class'HarborOptions';
    RingsLeft = 1;
    if (Options != None)
        RingsLeft = Clamp(Options.Rings, 1, 8);
    SetTimer(2.0, true);
}

event Timer()
{
    TriggerEvent(Event, self, None);
    RingsLeft--;
    if (RingsLeft <= 0)
        SetTimer(0.0, false);
}

defaultproperties
{
    bHidden=True
    bStatic=False
}
