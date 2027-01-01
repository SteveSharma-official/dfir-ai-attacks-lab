rule SIM_Loader_Strings
{
    meta:
        description = "Lab only. Strings shared by variants 1 to 4."
    strings:
        $a = "model_request.json"
        $b = "staged_list.txt"
        $c = "SIMKEY-NOT-REAL"
    condition:
        filesize < 50KB and 2 of them
}
