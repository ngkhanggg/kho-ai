import { Plus } from "lucide-react";
import ButtonWithIcon from "../../../components/ButtonWithIcon";
import ButtonWithoutIcon from "../../../components/ButtonWithoutIcon";
import ClearFilter from "../../../components/ClearFilter";
import BackArrow from "../../../components/BackArrow";

export default function SalesHistoryPage() {
    return(
        <>
            <div>
                <ButtonWithoutIcon buttonStyle="button-primary"/>
                <ButtonWithIcon icon={<Plus/>} buttonStyle="button-primary"/>
                <ButtonWithIcon icon={<Plus/>} buttonStyle="button-disabled" />
                <ButtonWithoutIcon buttonStyle="button-small"/>
                <ButtonWithoutIcon buttonStyle="button-error"/>
                <ButtonWithoutIcon buttonStyle="button-hollowed"/>
                <ButtonWithoutIcon buttonStyle="button-filled"/>

            </div>

            <div className="flex gap-4">
                <ClearFilter/>
                <BackArrow/>
            </div>
        </>
    )
}