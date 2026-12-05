// Adapted from OpenATS's Base UI dropdown menu. See docs/OpenATS-LICENSE.txt.
import { Menu } from '@base-ui/react/menu'
import type { ReactElement, ReactNode } from 'react'
import { Link } from 'react-router'

export function DropdownMenu({trigger,children,align='end'}:{trigger:ReactElement;children:ReactNode;align?:'start'|'end'}) {
  return <Menu.Root modal={false}>
    <Menu.Trigger render={trigger}/>
    <Menu.Portal><Menu.Positioner className="menu-positioner" align={align} sideOffset={7}>
      <Menu.Popup className="workspace-menu">{children}</Menu.Popup>
    </Menu.Positioner></Menu.Portal>
  </Menu.Root>
}

export function MenuLink({to,children,state}:{to:string;children:ReactNode;state?:unknown}) {
  return <Menu.LinkItem closeOnClick render={<Link to={to} state={state}/>}>{children}</Menu.LinkItem>
}

export function MenuAction({children,onClick,disabled,danger}:{children:ReactNode;onClick:()=>void;disabled?:boolean;danger?:boolean}) {
  return <Menu.Item disabled={disabled} className={danger?'menu-danger':undefined} onClick={onClick}>{children}</Menu.Item>
}
