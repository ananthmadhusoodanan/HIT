// App.js
import * as React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import CatalogueFormScreen from './src/screens/CatalogueFormScreen';
import Step2Screen from './src/screens/Step2Screen';

const Stack = createStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator
        screenOptions={{
          headerShown: false,
          cardStyle: { backgroundColor: '#FBF8F5' },
        }}
      >
        <Stack.Screen name="Step1" component={CatalogueFormScreen} />
        <Stack.Screen name="Step2" component={Step2Screen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
